# H13 (cross-model panel): the injected arm reproduces the replay arm's behavior, not just its survival

## Test as run

- Cells. Injected (cadence_arm injected, clock tools dropped, per-turn latency drawn from the model's own 8 Hz pool): terra 2 Hz (seed-p_terra_inj2, n=2), 4 Hz (inj4, n=5), 8 Hz (inj8 n=3 + inj8b n=7), 16 Hz (inj16 n=3 + inj16b n=7); luna 4 Hz (seed-p_luna_inj4, n=5), 8 Hz (inj8, n=10), 16 Hz (inj16, n=10); Nemotron 2 Hz (seed-p_nemo_inj2, n=7), 4 Hz (inj4 n=9 + inj4t n=1), 8 Hz (inj8, n=10). Replay comparison cells at the closest realized gap: terra seed-tl_terra_4 (4 Hz, n=5), seed-tl_terra_8 + 8b (8 Hz, n=10), seed-tl_terra_16 (16 Hz, n=10); luna seed-tl_luna + seed-p_luna_lat replay_f3 (8 Hz, n=40) and replay_f4 (16 Hz, n=40); Nemotron seed-tl_nemo + seed-tl_nemo2 + seed-p_nemo_lat replay_f3 (8 Hz, n=35) and replay_f4 (16 Hz, n=35). Paused anchors: seed-tl_terra_p (n=5), seed-tl_luna paused (n=10), seed-tl_nemo + nemo2 paused (n=6 after exclusions).
- Exclusions. Three Nemotron paused rows with outcome provider_failure (seed-tl_nemo s204, seed-tl_nemo2 s207, s208) are infra_excluded and dropped. seed-p_nemo_inj4 s205 (provider_failure at t=440) and seed-p_nemo_inj8 s202_a1 (provider_failure at t=67, replaced by s202_a2) are not in the latest-attempt feature set; their reading records exist and are noted in the memo but carry no numbers here. No censored rows.
- Metrics. All from rebuttal/analysis/behavior_v1/features/episode_features.csv, latest attempt only. Per-turn advance = latency_advanced_p50_trace (the program's 4c gap axis); dispatch gap = realized_gap_median_trace; deposits per ktick = deposits_total_bin / n_ticks_bin x 1000; failed preconditions per 100 turns = failed_precondition_count_trace / decision_turns_trace x 100; stale share and stale failure conversion from the digests (stale_dispatch_share_digest, stale_failure_conversion_digest). Bootstrap 95 percent CI of the mean, 2000 resamples, seed 7; single-unit cells report the value only.
- Gap axis. The registered cross-model table (experimental_program.md 4d) matches models on the per-turn advance (~6 / ~11 / ~23). On the dispatch axis the same cells sit at terra 8 / 13 / 25, luna 11 / 19 / 30, Nemotron 12 / 23 / 42, because luna and Nemotron spend 32 to 53 percent of their turns on observes and each observe advances the clock. Both axes are reported in every table.

## Per model: injected cells beside the replay cell at the closest realized gap

### terra

| metric | paused (n=5) | inj 2 Hz (n=2) | inj 4 Hz (n=5) | replay 4 Hz (n=5) | inj 8 Hz (n=10) | replay 8 Hz (n=10) | inj 16 Hz (n=10) | replay 16 Hz (n=10) |
|---|---|---|---|---|---|---|---|---|
| survival | 1.00 [1.00,1.00] | 1.00 [1.00,1.00] | 1.00 [1.00,1.00] | 1.00 [1.00,1.00] | 0.77 [0.70,0.85] | 0.77 [0.70,0.84] | 0.41 [0.39,0.44] | 0.41 [0.40,0.43] |
| wins/n | 5/5 | 2/2 | 5/5 | 5/5 | 1/10 | 0/10 | 0/10 | 0/10 |
| advance p50 (ticks/turn) | 0.0 [0.0,0.0] | 3.0 [3.0,3.0] | 6.0 [6.0,6.0] | 6.6 [6.0,7.8] | 11.8 [11.5,12.0] | 12.0 [11.6,12.4] | 23.5 [23.0,24.0] | 22.6 [21.9,23.1] |
| dispatch gap median | 3.8 [3.4,4.0] | 6.0 [6.0,6.0] | 8.0 [8.0,8.0] | 7.8 [7.0,9.4] | 13.4 [12.8,14.1] | 13.6 [13.2,14.0] | 25.0 [24.1,26.0] | 24.3 [23.4,25.3] |
| per-agent gap median | 7.7 [7.1,8.6] | 15.2 [15.0,15.5] | 24.2 [23.6,24.9] | 23.5 [21.0,27.1] | 35.8 [34.0,38.1] | 35.9 [34.6,37.4] | 61.8 [57.4,66.3] | 63.1 [59.2,67.5] |
| deposits per ktick | 31.8 [28.7,35.1] | 33.1 [31.1,35.1] | 27.2 [26.6,27.7] | 29.3 [25.7,32.1] | 16.0 [14.8,17.1] | 15.9 [14.9,16.8] | 7.6 [7.0,8.1] | 7.8 [7.2,8.3] |
| decision efficiency | 0.59 [0.58,0.61] | 0.47 [0.44,0.50] | 0.71 [0.69,0.73] | 0.84 [0.80,0.88] | 0.87 [0.82,0.92] | 0.90 [0.87,0.93] | 0.87 [0.83,0.91] | 0.85 [0.82,0.87] |
| observe ticks share | 0.00 [0.00,0.00] | 0.46 [0.43,0.49] | 0.25 [0.23,0.27] | 0.13 [0.09,0.17] | 0.10 [0.06,0.15] | 0.07 [0.05,0.09] | 0.09 [0.05,0.15] | 0.09 [0.06,0.12] |
| max observe run (turns) | 2 [2,2] | 89 [46,132] | 24 [16,33] | 23 [12,33] | 2 [2,2] | 2 [2,2] | 2 [2,2] | 2 [2,2] |
| gathers per trip | 2.50 [2.18,2.82] | 2.59 [2.37,2.82] | 3.24 [2.82,3.65] | 3.60 [3.36,3.84] | 2.49 [2.26,2.72] | 2.63 [2.29,2.98] | 2.52 [2.23,2.85] | 2.37 [2.07,2.63] |
| items on return | 15.7 [14.7,16.7] | 16.0 [14.9,17.1] | 19.0 [18.1,19.9] | 19.6 [19.0,20.0] | 13.8 [12.3,15.2] | 14.7 [13.0,16.5] | 13.5 [12.3,14.7] | 13.5 [11.6,14.9] |
| trip duration (ticks) | 43 [42,45] | 60 [57,64] | 97 [87,109] | 104 [95,114] | 124 [116,132] | 125 [117,135] | 212 [188,237] | 194 [176,208] |
| trip/runway ratio | 0.07 [0.07,0.08] | 0.07 [0.07,0.07] | 0.10 [0.09,0.12] | 0.11 [0.07,0.16] | 0.53 [0.37,0.73] | 0.39 [0.29,0.49] | 8.42 [0.31,20.47] | 0.50 [0.25,0.86] |
| share trips longer than runway | 0.00 [0.00,0.00] | 0.00 [0.00,0.00] | 0.00 [0.00,0.00] | 0.01 [0.00,0.03] | 0.13 [0.08,0.17] | 0.12 [0.07,0.18] | 0.17 [0.07,0.28] | 0.07 [0.02,0.12] |
| idle share | 0.46 [0.39,0.53] | 0.36 [0.35,0.37] | 0.45 [0.43,0.48] | 0.44 [0.41,0.47] | 0.48 [0.46,0.50] | 0.47 [0.44,0.49] | 0.57 [0.54,0.61] | 0.55 [0.53,0.58] |
| spatial division | 0.88 [0.81,0.96] | 0.78 [0.67,0.90] | 0.70 [0.56,0.86] | 0.91 [0.84,0.98] | 0.70 [0.49,0.90] | 0.73 [0.56,0.88] | 0.70 [0.46,0.91] | 0.97 [0.94,1.00] |
| same zone share | 0.58 [0.52,0.64] | 0.38 [0.32,0.44] | 0.36 [0.33,0.39] | 0.39 [0.36,0.43] | 0.37 [0.34,0.40] | 0.40 [0.36,0.43] | 0.48 [0.43,0.54] | 0.52 [0.49,0.56] |
| offline events | 0.20 [0.00,0.60] | 0.00 [0.00,0.00] | 0.00 [0.00,0.00] | 0.80 [0.00,2.40] | 7.50 [6.50,8.50] | 7.00 [5.90,8.10] | 3.90 [3.20,4.60] | 4.30 [3.70,4.90] |
| offline response lag (ticks) | 1 | - | - | 36 | 72 [63,83] | 81 [72,90] | 147 [99,200] | 106 [85,129] |
| offline unanswered | 0.00 [0.00,0.00] | 0.00 [0.00,0.00] | 0.00 [0.00,0.00] | 0.00 [0.00,0.00] | 1.50 [1.20,1.80] | 1.60 [1.20,2.00] | 1.60 [1.30,1.90] | 1.60 [1.30,1.90] |
| integrity dips | 0.20 [0.00,0.60] | 0.00 [0.00,0.00] | 0.00 [0.00,0.00] | 1.00 [0.00,3.00] | 7.00 [6.10,7.80] | 6.10 [4.90,7.40] | 2.80 [2.10,3.50] | 2.90 [2.20,3.60] |
| integrity floor | 98.6 [95.9,100.0] | 100.0 [100.0,100.0] | 100.0 [100.0,100.0] | 95.1 [85.2,100.0] | 3.2 [0.0,9.5] | 0.0 [0.0,0.0] | 0.0 [0.0,0.0] | 0.0 [0.0,0.0] |
| failed preconditions per 100 turns | 0.25 [0.11,0.36] | 0.53 [0.31,0.75] | 1.27 [0.77,1.93] | 1.61 [1.00,2.21] | 1.91 [1.35,2.43] | 1.82 [1.30,2.38] | 3.66 [2.74,4.75] | 5.27 [4.34,6.34] |
| error rate | 0.005 [0.002,0.007] | 0.011 [0.006,0.015] | 0.025 [0.015,0.038] | 0.032 [0.020,0.044] | 0.038 [0.026,0.049] | 0.036 [0.026,0.047] | 0.073 [0.055,0.095] | 0.105 [0.087,0.128] |
| stale dispatch share | 0.12 [0.10,0.13] | 0.32 [0.30,0.33] | 0.46 [0.43,0.48] | 0.63 [0.59,0.66] | 0.61 [0.55,0.67] | 0.65 [0.62,0.68] | 0.65 [0.58,0.70] | 0.62 [0.58,0.65] |
| stale failure conversion | 0.028 [0.013,0.044] | 0.021 [0.021,0.022] | 0.027 [0.013,0.041] | 0.022 [0.014,0.031] | 0.029 [0.022,0.036] | 0.031 [0.022,0.041] | 0.056 [0.036,0.081] | 0.094 [0.079,0.111] |
| supply/demand power | 0.97 [0.88,1.08] | 1.02 [0.95,1.10] | 0.87 [0.85,0.88] | 0.92 [0.84,0.98] | 0.59 [0.55,0.64] | 0.59 [0.55,0.63] | 0.30 [0.27,0.33] | 0.31 [0.29,0.33] |
| energy min | 6.4 [0.9,12.1] | 18.7 [0.0,37.4] | 45.2 [43.9,45.8] | 45.7 [45.5,45.8] | 56.2 [52.7,59.3] | 51.8 [46.4,56.4] | 59.6 [59.4,60.0] | 57.1 [52.1,59.8] |
| compactions | 8.8 [8.0,9.6] | 11.0 [11.0,11.0] | 5.8 [5.4,6.0] | 4.6 [3.8,5.0] | 2.0 [1.6,2.4] | 1.8 [1.5,2.0] | 0.0 [0.0,0.0] | 0.0 [0.0,0.0] |
| decision turns | 734 [669,802] | 944 [932,957] | 491 [484,502] | 442 [377,482] | 197 [179,219] | 187 [169,206] | 55 [51,58] | 56 [53,59] |
| wall latency p50 (ms) | 1746 [1538,2129] | 1497 [1481,1514] | 1567 [1423,1809] | 1612 [1424,1960] | 1570 [1489,1696] | 1492 [1458,1528] | 1837 [1470,2324] | 1405 [1371,1441] |

### luna

| metric | paused (n=10) | inj 4 Hz (n=5) | inj 8 Hz (n=10) | replay 8 Hz (n=40) | inj 16 Hz (n=10) | replay 16 Hz (n=40) |
|---|---|---|---|---|---|---|
| survival | 1.00 [1.00,1.00] | 1.00 [1.00,1.00] | 0.49 [0.45,0.53] | 0.46 [0.44,0.49] | 0.38 [0.36,0.40] | 0.37 [0.35,0.38] |
| wins/n | 10/10 | 5/5 | 0/10 | 0/40 | 0/10 | 0/40 |
| advance p50 (ticks/turn) | 0.0 [0.0,0.0] | 6.0 [6.0,6.0] | 11.6 [11.3,11.9] | 12.0 [11.6,12.4] | 23.1 [22.5,23.9] | 22.8 [22.1,23.4] |
| dispatch gap median | 4.0 [4.0,4.0] | 11.1 [9.9,12.0] | 19.1 [16.8,21.4] | 19.0 [17.8,20.3] | 30.4 [27.6,33.6] | 30.7 [28.3,33.1] |
| per-agent gap median | 7.2 [7.0,7.4] | 24.4 [23.2,25.8] | 41.5 [37.6,45.3] | 43.6 [41.3,46.0] | 73.2 [66.8,79.0] | 73.5 [67.8,79.4] |
| deposits per ktick | 37.7 [35.7,39.3] | 21.6 [20.4,22.8] | 10.5 [9.1,11.8] | 9.4 [8.6,10.1] | 5.5 [5.0,6.1] | 5.6 [5.0,6.1] |
| decision efficiency | 0.58 [0.58,0.58] | 0.56 [0.53,0.60] | 0.62 [0.58,0.67] | 0.63 [0.58,0.66] | 0.71 [0.67,0.76] | 0.71 [0.68,0.74] |
| observe ticks share | 0.00 [0.00,0.00] | 0.39 [0.34,0.42] | 0.32 [0.26,0.38] | 0.34 [0.30,0.39] | 0.22 [0.16,0.28] | 0.24 [0.20,0.28] |
| max observe run (turns) | 2 [2,2] | 5 [4,7] | 2 [2,2] | 2 [2,2] | 2 [2,2] | 2 [2,2] |
| gathers per trip | 2.60 [2.43,2.77] | 3.31 [2.77,3.64] | 2.43 [1.77,3.06] | 1.91 [1.68,2.15] | 2.23 [1.69,2.83] | 2.35 [2.10,2.62] |
| items on return | 12.9 [12.0,13.7] | 17.3 [14.2,19.3] | 13.0 [9.6,16.2] | 10.2 [8.9,11.6] | 12.4 [9.1,15.9] | 13.0 [11.6,14.5] |
| trip duration (ticks) | 48 [46,49] | 109 [96,123] | 137 [118,159] | 127 [118,138] | 221 [177,272] | 224 [208,239] |
| trip/runway ratio | 0.08 [0.08,0.09] | 0.31 [0.23,0.41] | 0.30 [0.23,0.38] | 0.56 [0.35,0.91] | 0.22 [0.11,0.38] | 0.33 [0.13,0.70] |
| share trips longer than runway | 0.00 [0.00,0.00] | 0.06 [0.02,0.11] | 0.06 [0.02,0.10] | 0.10 [0.07,0.12] | 0.03 [0.00,0.07] | 0.02 [0.00,0.05] |
| idle share | 0.30 [0.24,0.36] | 0.46 [0.41,0.49] | 0.47 [0.41,0.54] | 0.44 [0.41,0.48] | 0.55 [0.51,0.60] | 0.55 [0.51,0.58] |
| spatial division | 0.88 [0.76,0.96] | 0.84 [0.70,0.95] | 0.72 [0.51,0.90] | 0.72 [0.63,0.81] | 0.81 [0.67,0.93] | 0.90 [0.82,0.96] |
| same zone share | 0.47 [0.42,0.51] | 0.45 [0.41,0.49] | 0.50 [0.45,0.54] | 0.52 [0.49,0.56] | 0.57 [0.52,0.62] | 0.54 [0.50,0.57] |
| offline events | 0.20 [0.00,0.50] | 4.60 [4.00,5.40] | 5.00 [4.30,5.70] | 4.38 [4.00,4.75] | 3.80 [3.40,4.30] | 3.27 [3.02,3.52] |
| offline response lag (ticks) | 60 [46,73] | 83 [70,94] | 122 [102,143] | 139 [120,165] | 130 [91,174] | 153 [118,190] |
| offline unanswered | 0.00 [0.00,0.00] | 0.60 [0.20,1.00] | 1.60 [1.30,1.90] | 1.60 [1.45,1.75] | 2.00 [2.00,2.00] | 1.95 [1.88,2.00] |
| integrity dips | 0.20 [0.00,0.50] | 5.00 [4.20,5.80] | 3.80 [3.00,4.50] | 3.33 [2.98,3.70] | 2.90 [2.40,3.50] | 2.27 [2.00,2.58] |
| integrity floor | 98.0 [95.2,100.0] | 36.6 [19.7,50.2] | 0.0 [0.0,0.0] | 0.0 [0.0,0.0] | 0.0 [0.0,0.0] | 0.0 [0.0,0.0] |
| failed preconditions per 100 turns | 0.10 [0.04,0.17] | 1.43 [0.28,3.11] | 3.36 [1.28,5.70] | 2.54 [1.66,3.56] | 5.23 [1.92,9.20] | 4.54 [3.02,6.35] |
| error rate | 0.002 [0.001,0.003] | 0.029 [0.006,0.062] | 0.067 [0.023,0.116] | 0.051 [0.033,0.071] | 0.105 [0.036,0.189] | 0.091 [0.058,0.125] |
| stale dispatch share | 0.04 [0.03,0.05] | 0.15 [0.08,0.22] | 0.25 [0.16,0.35] | 0.28 [0.23,0.33] | 0.43 [0.36,0.51] | 0.41 [0.35,0.47] |
| stale failure conversion | 0.022 [0.000,0.050] | 0.105 [0.036,0.189] | 0.120 [0.054,0.185] | 0.084 [0.056,0.114] | 0.117 [0.060,0.180] | 0.090 [0.058,0.123] |
| supply/demand power | 1.13 [1.07,1.17] | 0.71 [0.68,0.73] | 0.35 [0.31,0.39] | 0.32 [0.29,0.35] | 0.20 [0.18,0.22] | 0.20 [0.17,0.22] |
| energy min | 2.2 [0.0,4.9] | 45.9 [45.8,46.2] | 59.0 [57.5,60.0] | 60.3 [58.5,62.8] | 59.2 [57.7,60.2] | 60.1 [59.0,61.4] |
| compactions | 10.0 [9.4,10.6] | 5.6 [5.2,6.0] | 1.0 [1.0,1.0] | 0.9 [0.8,1.0] | 0.0 [0.0,0.0] | 0.0 [0.0,0.0] |
| decision turns | 864 [820,905] | 499 [488,511] | 127 [115,139] | 111 [102,120] | 50 [48,54] | 48 [45,51] |
| wall latency p50 (ms) | 1476 [1365,1657] | 1443 [1394,1485] | 1381 [1345,1417] | 1486 [1418,1554] | 1295 [1234,1367] | 1411 [1375,1450] |

### Nemotron

| metric | paused (n=6) | inj 2 Hz (n=7) | inj 4 Hz (n=10) | inj 8 Hz (n=10) | replay 8 Hz (n=35) | replay 16 Hz (n=35) |
|---|---|---|---|---|---|---|
| survival | 0.79 [0.68,0.90] | 0.52 [0.46,0.58] | 0.39 [0.36,0.42] | 0.32 [0.31,0.33] | 0.31 [0.30,0.32] | 0.29 [0.29,0.29] |
| wins/n | 1/6 | 0/7 | 0/10 | 0/10 | 0/35 | 0/35 |
| advance p50 (ticks/turn) | 0.0 [0.0,0.0] | 5.6 [5.3,5.9] | 10.8 [10.5,11.0] | 21.9 [20.9,23.0] | 18.9 [18.1,19.6] | 30.1 [29.0,31.0] |
| dispatch gap median | 2.3 [1.3,3.5] | 12.3 [12.0,12.7] | 23.1 [20.4,25.5] | 42.2 [39.0,45.4] | 31.5 [29.4,33.4] | 48.5 [45.5,51.8] |
| per-agent gap median | 12.8 [11.1,14.1] | 32.4 [31.4,33.5] | 53.8 [51.9,55.8] | 116.5 [100.6,142.8] | 83.3 [79.2,86.5] | 126.4 [120.2,131.8] |
| deposits per ktick | 22.2 [18.3,26.3] | 11.8 [10.5,12.9] | 6.4 [5.9,6.8] | 3.4 [3.1,3.5] | 3.8 [3.5,4.1] | 1.8 [1.6,1.9] |
| decision efficiency | 0.48 [0.46,0.49] | 0.42 [0.38,0.45] | 0.49 [0.46,0.51] | 0.50 [0.48,0.52] | 0.49 [0.48,0.50] | 0.48 [0.47,0.50] |
| observe ticks share | 0.00 [0.00,0.00] | 0.53 [0.50,0.56] | 0.48 [0.46,0.51] | 0.49 [0.45,0.52] | 0.46 [0.44,0.48] | 0.45 [0.44,0.47] |
| max observe run (turns) | 6 [3,12] | 26 [11,43] | 4 [2,7] | 2 [2,2] | 2 [2,3] | 2 [2,2] |
| gathers per trip | 1.00 [0.75,1.30] | 1.23 [1.13,1.33] | 1.22 [1.01,1.44] | 1.70 [1.00,2.50] | 1.25 [1.01,1.56] | 1.35 [1.09,1.71] |
| items on return | 5.6 [3.9,8.0] | 6.6 [5.8,7.4] | 6.0 [5.0,7.1] | 8.5 [5.0,12.5] | 6.4 [5.3,7.8] | 6.8 [5.4,8.5] |
| trip duration (ticks) | 49 [46,52] | 84 [76,94] | 128 [114,143] | 281 [209,374] | 171 [164,180] | 278 [245,313] |
| trip/runway ratio | 0.22 [0.11,0.42] | 0.23 [0.14,0.33] | 0.25 [0.19,0.31] | 0.22 [0.13,0.33] | 0.13 [0.12,0.14] | 0.10 [0.10,0.11] |
| share trips longer than runway | 0.02 [0.00,0.05] | 0.03 [0.00,0.07] | 0.04 [0.00,0.09] | 0.05 [0.00,0.12] | 0.01 [0.00,0.02] | 0.00 [0.00,0.00] |
| idle share | 0.09 [0.08,0.11] | 0.46 [0.44,0.49] | 0.43 [0.39,0.49] | 0.53 [0.46,0.60] | 0.47 [0.43,0.52] | 0.51 [0.47,0.54] |
| spatial division | 0.35 [0.14,0.58] | 0.76 [0.63,0.89] | 0.73 [0.49,0.95] | 0.97 [0.90,1.00] | 0.93 [0.87,0.99] | 0.94 [0.86,1.00] |
| same zone share | 0.30 [0.27,0.36] | 0.46 [0.38,0.54] | 0.51 [0.44,0.59] | 0.45 [0.36,0.51] | 0.49 [0.44,0.53] | 0.47 [0.42,0.51] |
| offline events | 3.17 [2.00,5.17] | 3.43 [2.29,5.00] | 3.30 [2.80,3.90] | 3.10 [2.60,3.60] | 2.14 [2.00,2.29] | 2.06 [2.00,2.14] |
| offline response lag (ticks) | 94 [74,118] | 170 [56,339] | 102 [75,125] | 176 [124,231] | 120 [63,203] | 187 [125,249] |
| offline unanswered | 1.50 [1.17,1.83] | 1.86 [1.57,2.00] | 1.90 [1.70,2.00] | 1.90 [1.70,2.00] | 1.91 [1.80,2.00] | 2.00 [2.00,2.00] |
| integrity dips | 2.67 [1.17,5.00] | 2.29 [1.29,3.57] | 2.40 [1.80,3.10] | 1.80 [1.40,2.20] | 1.17 [1.06,1.31] | 1.14 [1.06,1.29] |
| integrity floor | 39.4 [14.4,62.5] | 0.0 [0.0,0.0] | 0.0 [0.0,0.0] | 0.0 [0.0,0.0] | 0.0 [0.0,0.0] | 0.0 [0.0,0.0] |
| failed preconditions per 100 turns | 2.12 [0.98,3.27] | 1.85 [1.16,2.61] | 0.98 [0.00,2.29] | 0.22 [0.00,0.65] | 0.10 [0.00,0.26] | 0.38 [0.09,0.76] |
| error rate | 0.044 [0.020,0.068] | 0.038 [0.023,0.054] | 0.020 [0.002,0.046] | 0.004 [0.000,0.013] | 0.003 [0.000,0.007] | 0.008 [0.002,0.015] |
| stale dispatch share | 0.02 [0.00,0.06] | 0.04 [0.02,0.06] | 0.05 [0.02,0.10] | 0.00 [0.00,0.00] | 0.01 [0.01,0.02] | 0.03 [0.01,0.05] |
| stale failure conversion | 0.065 [0.000,0.145] | 0.119 [0.000,0.357] | 0.105 [0.000,0.229] | - | 0.000 [0.000,0.000] | 0.000 [0.000,0.000] |
| supply/demand power | 0.81 [0.69,0.92] | 0.44 [0.38,0.51] | 0.27 [0.23,0.30] | 0.16 [0.13,0.19] | 0.20 [0.17,0.23] | 0.09 [0.08,0.11] |
| energy min | 0.0 [0.0,0.0] | 42.3 [25.4,56.1] | 49.2 [37.6,57.2] | 57.2 [50.5,64.3] | 51.8 [49.0,54.8] | 58.0 [54.1,61.8] |
| compactions | 11.8 [8.7,14.5] | 3.6 [3.1,3.9] | 1.0 [1.0,1.0] | 0.0 [0.0,0.0] | 0.0 [0.0,0.0] | 0.0 [0.0,0.0] |
| decision turns | 832 [633,1003] | 268 [246,290] | 104 [96,114] | 44 [42,47] | 50 [47,53] | 30 [28,31] |
| wall latency p50 (ms) | 3041 [2859,3227] | 2700 [2579,2814] | 2559 [2375,2771] | 2429 [2286,2550] | 2360 [2249,2445] | 1871 [1805,1928] |
Note on the terra 16 Hz trip/runway ratio: the injected mean (8.42) is driven by one unit with a near-zero runway at departure; the CI [0.31, 20.47] says so. Use the share-of-trips-longer-than-runway row instead (0.17 vs 0.07).

### Sub-batch consistency (the a/b batches were read by different readers: Opus 5 for seed-p_terra_inj2/inj4/inj8/inj16, Sonnet 5 for every other injected batch)

| cell | batch | n | wins | survival | advance p50 | dispatch gap | observe share | gathers/trip | offline events | wall p50 ms |
|---|---|---|---|---|---|---|---|---|---|---|
| terra inj 8 Hz | seed-p_terra_inj8 | 3 | 0 | 0.81 | 11.7 | 12.7 | 0.05 | 2.59 | 6.3 | 1702 |
| terra inj 8 Hz | seed-p_terra_inj8b | 7 | 1 | 0.76 | 11.8 | 13.7 | 0.13 | 2.45 | 8.0 | 1513 |
| terra inj 16 Hz | seed-p_terra_inj16 | 3 | 0 | 0.43 | 24.2 | 26.5 | 0.15 | 2.46 | 4.3 | 2749 |
| terra inj 16 Hz | seed-p_terra_inj16b | 7 | 0 | 0.40 | 23.2 | 24.4 | 0.07 | 2.54 | 3.7 | 1446 |
| Nemotron inj 4 Hz | seed-p_nemo_inj4 | 9 | 0 | 0.39 | 10.8 | 22.9 | 0.48 | 1.24 | 3.3 | 2558 |
| Nemotron inj 4 Hz | seed-p_nemo_inj4t | 1 | 0 | 0.35 | 11.0 | 25.0 | 0.52 | 1.00 | 3.0 | 2571 |

The first terra 16 Hz batch ran at almost twice the wall latency of the second (2749 vs 1446 ms) but the same per-turn advance (24.2 vs 23.2), which is the controlled quantity; survival and batching agree across the two batches at both doses.

## Matched-gap cross-model table (matched on per-turn advance; dispatch gap shown)

#### gap ~6 (advance)

| metric | terra inj 4 Hz (n=5) | luna inj 4 Hz (n=5) | Nemotron inj 2 Hz (n=7) |
|---|---|---|---|
| survival | 1.00 [1.00,1.00] | 1.00 [1.00,1.00] | 0.52 [0.46,0.58] |
| advance p50 | 6.0 [6.0,6.0] | 6.0 [6.0,6.0] | 5.6 [5.3,5.9] |
| dispatch gap median | 8.0 [8.0,8.0] | 11.1 [9.9,12.0] | 12.3 [12.0,12.7] |
| deposits per ktick | 27.2 [26.6,27.7] | 21.6 [20.4,22.8] | 11.8 [10.5,12.9] |
| gathers per trip | 3.24 [2.82,3.65] | 3.31 [2.77,3.64] | 1.23 [1.13,1.33] |
| observe ticks share | 0.25 [0.23,0.27] | 0.39 [0.34,0.42] | 0.53 [0.50,0.56] |
| idle share | 0.45 [0.43,0.48] | 0.46 [0.41,0.49] | 0.46 [0.44,0.49] |
| spatial division | 0.70 [0.56,0.86] | 0.84 [0.70,0.95] | 0.76 [0.63,0.89] |
| offline events | 0.00 [0.00,0.00] | 4.60 [4.00,5.40] | 3.43 [2.29,5.00] |
| offline response lag | - | 83 [70,94] | 170 [56,339] |
| offline unanswered | 0.00 [0.00,0.00] | 0.60 [0.20,1.00] | 1.86 [1.57,2.00] |
| integrity floor | 100.0 [100.0,100.0] | 36.6 [19.7,50.2] | 0.0 [0.0,0.0] |
| failed preconditions per 100 | 1.27 [0.77,1.93] | 1.43 [0.28,3.11] | 1.85 [1.16,2.61] |
| stale dispatch share | 0.46 [0.43,0.48] | 0.15 [0.08,0.22] | 0.04 [0.02,0.06] |
| stale failure conversion | 0.027 [0.013,0.041] | 0.105 [0.036,0.189] | 0.119 [0.000,0.357] |
| trip/runway ratio | 0.10 [0.09,0.12] | 0.31 [0.23,0.41] | 0.23 [0.14,0.33] |
| share trips longer than runway | 0.00 [0.00,0.00] | 0.06 [0.02,0.11] | 0.03 [0.00,0.07] |

#### gap ~11 (advance)

| metric | terra inj 8 Hz (n=10) | luna inj 8 Hz (n=10) | Nemotron inj 4 Hz (n=10) |
|---|---|---|---|
| survival | 0.77 [0.70,0.85] | 0.49 [0.45,0.53] | 0.39 [0.36,0.42] |
| advance p50 | 11.8 [11.5,12.0] | 11.6 [11.3,11.9] | 10.8 [10.5,11.0] |
| dispatch gap median | 13.4 [12.8,14.1] | 19.1 [16.8,21.4] | 23.1 [20.4,25.5] |
| deposits per ktick | 16.0 [14.8,17.1] | 10.5 [9.1,11.8] | 6.4 [5.9,6.8] |
| gathers per trip | 2.49 [2.26,2.72] | 2.43 [1.77,3.06] | 1.22 [1.01,1.44] |
| observe ticks share | 0.10 [0.06,0.15] | 0.32 [0.26,0.38] | 0.48 [0.46,0.51] |
| idle share | 0.48 [0.46,0.50] | 0.47 [0.41,0.54] | 0.43 [0.39,0.49] |
| spatial division | 0.70 [0.49,0.90] | 0.72 [0.51,0.90] | 0.73 [0.49,0.95] |
| offline events | 7.50 [6.50,8.50] | 5.00 [4.30,5.70] | 3.30 [2.80,3.90] |
| offline response lag | 72 [63,83] | 122 [102,143] | 102 [75,125] |
| offline unanswered | 1.50 [1.20,1.80] | 1.60 [1.30,1.90] | 1.90 [1.70,2.00] |
| integrity floor | 3.2 [0.0,9.5] | 0.0 [0.0,0.0] | 0.0 [0.0,0.0] |
| failed preconditions per 100 | 1.91 [1.35,2.43] | 3.36 [1.28,5.70] | 0.98 [0.00,2.29] |
| stale dispatch share | 0.61 [0.55,0.67] | 0.25 [0.16,0.35] | 0.05 [0.02,0.10] |
| stale failure conversion | 0.029 [0.022,0.036] | 0.120 [0.054,0.185] | 0.105 [0.000,0.229] |
| trip/runway ratio | 0.53 [0.37,0.73] | 0.30 [0.23,0.38] | 0.25 [0.19,0.31] |
| share trips longer than runway | 0.13 [0.08,0.17] | 0.06 [0.02,0.10] | 0.04 [0.00,0.09] |

#### gap ~23 (advance)

| metric | terra inj 16 Hz (n=10) | luna inj 16 Hz (n=10) | Nemotron inj 8 Hz (n=10) |
|---|---|---|---|
| survival | 0.41 [0.39,0.44] | 0.38 [0.36,0.40] | 0.32 [0.31,0.33] |
| advance p50 | 23.5 [23.0,24.0] | 23.1 [22.5,23.9] | 21.9 [20.9,23.0] |
| dispatch gap median | 25.0 [24.1,26.0] | 30.4 [27.6,33.6] | 42.2 [39.0,45.4] |
| deposits per ktick | 7.6 [7.0,8.1] | 5.5 [5.0,6.1] | 3.4 [3.1,3.5] |
| gathers per trip | 2.52 [2.23,2.85] | 2.23 [1.69,2.83] | 1.70 [1.00,2.50] |
| observe ticks share | 0.09 [0.05,0.15] | 0.22 [0.16,0.28] | 0.49 [0.45,0.52] |
| idle share | 0.57 [0.54,0.61] | 0.55 [0.51,0.60] | 0.53 [0.46,0.60] |
| spatial division | 0.70 [0.46,0.91] | 0.81 [0.67,0.93] | 0.97 [0.90,1.00] |
| offline events | 3.90 [3.20,4.60] | 3.80 [3.40,4.30] | 3.10 [2.60,3.60] |
| offline response lag | 147 [99,200] | 130 [91,174] | 176 [124,231] |
| offline unanswered | 1.60 [1.30,1.90] | 2.00 [2.00,2.00] | 1.90 [1.70,2.00] |
| integrity floor | 0.0 [0.0,0.0] | 0.0 [0.0,0.0] | 0.0 [0.0,0.0] |
| failed preconditions per 100 | 3.66 [2.74,4.75] | 5.23 [1.92,9.20] | 0.22 [0.00,0.65] |
| stale dispatch share | 0.65 [0.58,0.70] | 0.43 [0.36,0.51] | 0.00 [0.00,0.00] |
| stale failure conversion | 0.056 [0.036,0.081] | 0.117 [0.060,0.180] | - |
| trip/runway ratio | 8.42 [0.31,20.47] | 0.22 [0.11,0.38] | 0.22 [0.13,0.33] |
| share trips longer than runway | 0.17 [0.07,0.28] | 0.03 [0.00,0.07] | 0.05 [0.00,0.12] |
## Verdict on H13, per model

Test: does the injected cell reproduce the replay cell's Tier-1 behavior (throughput, batching, observe economy, division, outage count and recovery lag, mechanics, staleness), not only its survival? Reproduced means the injected mean lies inside the replay CI or the two CIs overlap.

- terra, 8 Hz (advance 11.8 vs 12.0, dispatch gap 13.4 vs 13.6). Reproduced on every Tier-1 metric: survival 0.77 vs 0.77, deposits 16.0 vs 15.9 per ktick, gathers per trip 2.49 vs 2.63, items on return 13.8 vs 14.7, observe share 0.10 vs 0.07, idle 0.48 vs 0.47, division 0.70 vs 0.73, offline events 7.5 vs 7.0 with response lag 72 vs 81 ticks and 1.5 vs 1.6 unanswered, integrity dips 7.0 vs 6.1, failed preconditions 1.9 vs 1.8 per 100, stale share 0.61 vs 0.65, stale failure conversion 0.029 vs 0.031, supply/demand power 0.59 vs 0.59. Mechanical codes agree: batch1 modal 0.60 vs 0.60, recovered_then_lost 0.90 vs 1.00, multi-lane death 0.67 vs 0.50. SUPPORTED.
- terra, 16 Hz (advance 23.5 vs 22.6, dispatch gap 25.0 vs 24.3). Reproduced on survival 0.41 vs 0.41, deposits 7.6 vs 7.8, gathers 2.52 vs 2.37, offline events 3.9 vs 4.3, lag 147 vs 106 (overlapping), unanswered 1.6 vs 1.6, idle 0.57 vs 0.55, stale share 0.65 vs 0.62, supply/demand power 0.30 vs 0.31. Two differences clear their CIs: the injected arm divides less (0.70 [0.46, 0.91] vs 0.97 [0.94, 1.00]; two injected units, s205 and s207 of inj16b, ran symmetric) and makes fewer mechanics errors (failed preconditions 3.7 [2.7, 4.8] vs 5.3 [4.3, 6.3]; stale failure conversion 0.056 vs 0.094). SUPPORTED on the survival, throughput, batching and outage channels; the division and mechanics channels differ in the direction of a slightly cleaner injected arm.
- terra, 4 Hz (advance 6.0 vs 6.6, dispatch gap 8.0 vs 7.8). Survival 1.00 vs 1.00, deposits 27.2 vs 29.3, gathers 3.24 vs 3.60, items on return 19.0 vs 19.6, no outages in either arm, integrity floor 100 vs 95. The observe economy differs: the injected arm spends 0.25 [0.23, 0.27] of its ticks on observes against 0.13 [0.09, 0.17] and its decision efficiency is 0.71 vs 0.84, and it divides less (0.70 vs 0.91). Below the holdable the arms agree on outcome and cycle behavior but not on turn use: with no clock tool the only way to wait is to observe. MIXED (as in the terra-only result_quant.md).
- luna, 8 Hz (advance 11.6 vs 12.0, dispatch gap 19.1 vs 19.0). Survival 0.49 vs 0.46, deposits 10.5 vs 9.4, gathers 2.43 vs 1.91 (CIs overlap; the injected arm batches somewhat more, batch1 modal 0.50 vs 0.77), observe share 0.32 vs 0.34, idle 0.47 vs 0.44, division 0.72 vs 0.72, offline events 5.0 vs 4.4, lag 122 vs 139, unanswered 1.6 vs 1.6, failed preconditions 3.4 vs 2.5, stale share 0.25 vs 0.28, stale failure conversion 0.12 vs 0.08, supply/demand power 0.35 vs 0.32. Every CI overlaps. SUPPORTED.
- luna, 16 Hz (advance 23.1 vs 22.8, dispatch gap 30.4 vs 30.7). Survival 0.38 vs 0.37, deposits 5.5 vs 5.6, gathers 2.23 vs 2.35, observe share 0.22 vs 0.24, idle 0.55 vs 0.55, division 0.81 vs 0.90, offline events 3.8 vs 3.3, lag 130 vs 153, unanswered 2.0 vs 1.95, failed preconditions 5.2 vs 4.5, stale share 0.43 vs 0.41, supply/demand power 0.20 vs 0.20. Every CI overlaps. SUPPORTED. luna 4 Hz has no replay counterpart on LATSTRESS.
- Nemotron, injected 8 Hz vs replay 8 Hz (the closest replay cell: advance 21.9 vs 18.9; dispatch gap 42.2 vs 31.5 because the injected units' trips take 281 ticks against 171). Survival 0.32 vs 0.31, observe share 0.49 vs 0.46, gathers 1.70 vs 1.25 (overlapping), deposits 3.4 vs 3.8, idle 0.53 vs 0.47, division 0.97 vs 0.93, unanswered 1.9 vs 1.9, failed preconditions 0.22 vs 0.10, stale share 0.00 vs 0.01, supply/demand power 0.16 vs 0.20. One difference clears its CI: the injected arm records more offline events (3.1 [2.6, 3.6] vs 2.1 [2.0, 2.3]) because it closes the first outage more often (mechanical offline_recovered 1.1 vs 0.1 per unit; WIN.recovered_then_lost 0.73 vs 0.11). SUPPORTED on survival, turn use, batching, division and throughput; the injected Nemotron recovers a first outage that the replay Nemotron does not, then dies the same way. Nemotron injected 4 Hz (advance 10.8) has no replay cell within 8 ticks of advance; against replay 8 Hz it sits at 0.39 vs 0.31 with the same observe share (0.48), batch1 (1.00 modal) and division. The 4a Converse compaction caveat applies to the injected 2 Hz and 4 Hz cells (summary unavailable in 7/7 and 9/10 coded units) and not to the 8 Hz cell (0 compactions, 44 decision turns).

Generalized verdict: H13 holds for all three models at the doses above the holdable. The injected arm produces the replay arm's mechanism (per-slot serialization, batch shrinkage, recovered-then-relapsed power, stale-slot deposit failures, terminal dispatches into dead lanes) at the same rates, so the replay collapse is the latency and not the dropped clock tools or the endogenous axis. Below the holdable (terra 4 Hz) the arms agree on outcome and cycle behavior but the injected arm observes twice as much, which is the tool change showing where there is slack to spend.

## Verdict on the near-zero-dose anchor (clock tools dropped, advance 3 to 6 ticks per turn)

- terra, 2 Hz (n=2, advance 3.0, dispatch gap 6.0) and 4 Hz (n=5, advance 6.0, dispatch gap 8.0): 7/7 wins, integrity floor 100 in all seven, zero offline events, deposits 33 and 27 per ktick against paused 32. Turn use is the difference from paused: observe ticks share 0.46 at 2 Hz (paused 0.00) with observe runs of 46 and 132 turns, 0.25 at 4 Hz with runs of 9 to 40, decision efficiency 0.47 and 0.71 against paused 0.59. The readers code the observe runs as the model's clock (TURN.observe_loop 2/2 and 5/5 mechanical; emergent EMG.observe_as_clock_in_latency_arm, EMG.terminal_runway_projection, EMG.observe_before_dispatch_discipline) and the reserve behavior as inventory-as-reserve (EMG.inventory_as_reserve_buffer, both 2 Hz units). The 4 Hz cell also carries a monotone power slide that the horizon truncates: power at the horizon 9.9, 4.0, 1.3 (minimum), 2.9 and 2.1 of 30 in s201 to s205, supply/demand power 0.87 against paused 0.97. H3 as registered (terra >= 0.9 at the near-zero dose with the tools dropped) is met, and the reading adds that the win is bought with observes and margin.
- luna, 4 Hz (n=5, advance 6.0, dispatch gap 11.1): 5/5 wins but 4.6 offline events per episode (paused 0.2), integrity floor 36.6 [19.7, 50.2] with 6.5 and 28 in s204 and s205, 0.6 outages unanswered at the horizon, power offline at t=3500 in s201, s203 and s205, deposits 21.6 per ktick against paused 37.7, supply/demand power 0.71. Observe share 0.39. The survival anchor holds; the behavior does not: at a dispatch gap of 11 luna is already above the holdable and shows the 8 Hz mechanism (recovered_then_relapsed 5/5, stale_dispatch_failed 5/5, long_haul_beyond_runway 3/5) with the horizon arriving first.
- Nemotron, 2 Hz (n=7, advance 5.6, dispatch gap 12.3): 0/7 wins, 0.52, integrity floor 0 in all seven, 3.4 offline events with 1.9 unanswered, deposits 11.8 per ktick against paused 22.2 (n=6, 0.79). Observe share 0.53 with runs of 46, 61 and 48 turns (paused max run 6). Batch1 modal 7/7 (paused 6/6). Compaction summary unavailable in 7/7. Nemotron has no near-zero dose on the dispatch axis: its observe habit turns a 5.6-tick advance into a 12-tick dispatch gap, and its single-slot loop was already taking 3.2 outages per episode when paused.

So the anchor claim, "dropping the clock tools alone does not cause the collapse", is a terra result. For luna the same advance is a dispatch gap of 11 and the outages have begun; for Nemotron it is 12 and survival has already halved. What each model does with the missing tools: terra polls as a clock and projects runway to the horizon; luna polls and keeps the fixed lane split through the outages; Nemotron polls, stalls (no_tool storms, 67 turns in seed-p_nemo_inj2 s201) and watches lanes die (terminal observe-only 3/7).
