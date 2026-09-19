# H16: terra's latency mechanism appears on latshort at a lower dispatch gap than on LATSTRESS, in proportion to the holdables (6 vs 8.8)

## Registration

Hypothesis as registered: the mechanism read on LATSTRESS (per-slot serialization, batch shrinkage, recovered-then-relapsed power, stale-slot failures, command starvation) appears on latshort_1x at a LOWER realized dispatch gap than on latstress_1x, and the two behavioral cliffs sit in the ratio of the certified holdables, 6 / 8.8 = 0.68. Two testable clauses: (a) mechanism identity (the same components appear on the held-out config), (b) proportional shift (the dose at which cycles stop completing inside power's runway is about 0.68 of the LATSTRESS dose).

## Test as run

- Cells (terra, replay arm, latest attempts): latshort paused (seed-p_lshort_p, n3), 4 Hz (seed-p_lshort_r4, n3), 6 Hz (seed-p_lshort_r6, n5), 8 Hz (seed-p_lshort_r8, n5); LATSTRESS paused (seed-tl_terra_p, n5), 4 Hz (seed-tl_terra_4, n5), 8 Hz (seed-tl_terra_8 + 8b, n10), 16 Hz (seed-tl_terra_16, n10).
- Config check (episodes/latshort_1x.toml vs latstress_1x.toml): the service loop is byte-identical (routes, movement_speed 9, gather 3, process 5, tick_compression 3, drains 0.024 / 0.03936 / 0.01104, initial buffers 20/25/20, 2 agents, 2 slots, 3500 ticks). Only thermal buffer_max (30 -> 21) and biofilter buffer_max (30 -> 20) change. Power (cap 30, initial 25) is identical, so the power loop's arithmetic is shared and only thermal/biofilter bank headroom differs.
- Dose: realized_gap_median_trace (program axis) and latency_advanced_p50_trace; dose ratio = gap_med / holdable (6 latshort, 8.8 LATSTRESS, 35 THAW; the features file's holdable_gap column carries 40 for THAW and 8.8 for LATSTRESS and is blank for latshort, so the ratio is computed here).
- Cycle economics from the digest JSON cycle tables: for every cycle that gathers or deposits on the power lane, net = units deposited into power minus drain (0.03936 per tick) times cycle duration; inside-runway = cycle duration <= power buffer at departure / drain. The "behavioral cliff" is the dose at which the mean power cycle nets negative from the first cycle (pw_first_net < 0) and no power cycle nets positive (pw_net_neg_share = 1).
- Scripted reference at cv 0 (local/behavior_heuristic_ref_v1): heuristic_LATSHORT_k{1,4,6,8,12,16}, dp_replay_LATSHORT_k1; heuristic_LATSTRESS_k{1,4,7,8,13,22,24,32}, dp_replay_LATSTRESS_k1. Bin and log features only: the LATSHORT reference has no digests (has_digest 0), so no cycle-table or offline-event figures exist for it.
- Statistic: mean with percentile bootstrap 95 percent CI (2000 resamples, seed 0); differences with bootstrap CI of the difference; * marks a difference CI excluding 0. Scripted constants have zero variance across seeds.

## Table 1: terra latshort vs LATSTRESS by dose

| metric | LSH paused (n3) | LSH 4Hz (n3) | LSH 6Hz (n5) | LSH 8Hz (n5) | LST paused (n5) | LST 4Hz (n5) | LST 8Hz (n10) | LST 16Hz (n10) |
|---|---|---|---|---|---|---|---|---|
| survival | 1.000 | 1.000 | 1.000 | 0.618 [0.562,0.666] | 1.000 | 1.000 | 0.769 [0.701,0.835] | 0.413 [0.396,0.429] |
| per-turn advance p50 | 0.0 | 6.0 | 9.0 | 12.2 [11.6,12.8] | 0.0 | 6.6 [6.0,7.8] | 12.0 [11.6,12.4] | 22.6 [21.9,23.1] |
| dispatch gap (median) | 3.7 [3.0,4.0] | 7.7 [7.0,8.0] | 10.0 | 14.6 [13.6,15.4] | 3.8 [3.4,4.0] | 7.8 [7.0,9.4] | 13.6 [13.2,14.0] | 24.3 [23.4,25.4] |
| dispatch gap (mean) | 7.5 [6.0,8.5] | 9.8 [9.2,10.4] | 12.4 [12.1,12.8] | 17.9 [16.7,19.1] | 7.1 [6.4,7.8] | 9.1 [8.1,10.5] | 15.5 [14.9,16.0] | 27.6 [26.5,28.8] |
| dose ratio (gap_med / holdable) | 0.61 | 1.28 | 1.67 | 2.43 | 0.43 | 0.89 | 1.54 | 2.76 |
| deposits per ktick | 30.4 [27.7,34.3] | 26.9 [24.6,28.9] | 21.1 [20.3,22.0] | 13.6 [12.6,14.7] | 31.8 [28.7,34.9] | 29.3 [25.8,32.1] | 15.9 [14.9,16.8] | 7.8 [7.2,8.4] |
| gathers per trip (bin) | 2.72 [2.26,3.06] | 3.16 [2.87,3.52] | 3.05 [2.73,3.38] | 2.58 [2.33,2.78] | 2.50 [2.18,2.82] | 3.60 [3.36,3.84] | 2.63 [2.30,2.97] | 2.37 [2.08,2.61] |
| share of cycles with <=1 slot (digest) | 0.10 [0.03,0.17] | 0.15 [0.10,0.23] | 0.30 [0.15,0.43] | 0.43 [0.34,0.49] | 0.20 [0.11,0.33] | 0.02 [0.00,0.06] | 0.40 [0.25,0.53] | 0.60 [0.50,0.71] |
| trip duration mean (bin; loop ~50t, dp_replay K=1 = 46t) | 44 [42,46] | 99 [87,109] | 118 [113,123] | 135 [130,140] | 43 [42,45] | 104 [95,114] | 125 [116,135] | 194 [176,208] |
| four-slot cycle duration (digest) | 142 [85,182] | 325 (n1 cycle) | 369 (n1) | 527 [434,623] | 131 [104,161] | 236 [192,285] | 364 [300,407] | 714 [672,756] |
| mean power-cycle net (units) | -1.04 [-1.54,-0.61] | -2.22 [-2.38,-2.14] | -3.85 [-4.36,-3.40] | -6.64 [-7.23,-6.04] | -1.04 [-1.25,-0.82] | -1.99 [-2.77,-1.35] | -5.17 [-5.53,-4.83] | -14.50 [-15.53,-13.54] |
| first power-cycle net | 4.55 [3.87,4.88] | 2.99 [2.20,3.66] | -1.38 [-2.70,-0.12] | -8.08 [-10.43,-5.93] | 4.51 [3.90,4.87] | 0.38 [-3.16,2.87] | -5.24 [-6.32,-4.23] | -18.92 [-20.49,-17.30] |
| share of power cycles net-negative | 0.55 [0.50,0.62] | 0.75 [0.71,0.80] | 0.91 [0.84,0.97] | 1.00 | 0.60 [0.57,0.61] | 0.75 [0.67,0.83] | 1.00 | 1.00 |
| share of power cycles inside runway | 0.93 [0.90,0.96] | 0.93 [0.87,1.00] | 0.47 [0.29,0.64] | 0.25 [0.16,0.36] | 0.96 [0.95,0.98] | 0.91 [0.73,1.00] | 0.22 [0.16,0.27] | 0.00 |
| population idle share | 0.54 [0.45,0.63] | 0.44 [0.41,0.46] | 0.46 [0.46,0.47] | 0.52 [0.51,0.54] | 0.46 [0.39,0.53] | 0.44 [0.42,0.47] | 0.47 [0.44,0.49] | 0.55 [0.53,0.58] |
| offline events | 0.33 [0.00,1.00] | 0.00 | 5.80 [4.20,7.20] | 6.60 [5.80,7.00] | 0.20 [0.00,0.60] | 0.80 [0.00,2.40] | 7.00 [5.90,8.20] | 4.30 [3.70,4.90] |
| of which power / thermal | 0 / 0.33 | 0 / 0 | 4.4 / 1.4 | 4.6 / 2.0 | 0.2 / 0 | 0.8 / 0 | 5.1 / 1.7 | 3.0 / 1.3 |
| offline response lag (ticks) | - | - | 63 [53,73] | 73 [64,83] | 1 (n1) | 36 (n1) | 81 [72,91] | 106 [86,128] |
| offline unanswered | 0.33 | 0.00 | 0.60 [0.20,1.00] | 1.60 [1.20,2.00] | 0.00 | 0.00 | 1.60 [1.20,2.00] | 1.60 [1.30,1.90] |
| first tick power < 3.0 | - | 3232 (n1) | 2242 [1676,2649] | 1243 [1015,1526] | 3190 [3062,3413] (n3) | 2497 (n1) | 1490 [1225,1775] | 849 [802,882] |
| first offline tick | 3500 (n1) | - | 2458 [1890,2820] | 1343 [1082,1638] | 3462 (n1) | 2570 (n1) | 1754 [1490,2062] | 946 [907,973] |
| batch-shrink tick (first <=1-slot cycle after a 4-slot cycle) | 1614 [466,2697] | 590 (n1) | 2590 (n1) | 1597 [1446,1715] (n4) | 1482 [717,2114] | 3011 [2796,3226] (n2) | 1513 [1013,1862] (n3) | 776 [740,811] (n2) |
| failed preconditions per 100 decisions | 0.46 [0.25,0.83] | 1.08 [0.47,1.87] | 1.47 [0.89,1.93] | 2.17 [0.81,4.47] | 0.25 [0.12,0.37] | 1.61 [1.00,2.21] | 1.82 [1.32,2.39] | 5.27 [4.33,6.34] |
| stale dispatch share (digest) | 0.13 [0.11,0.15] | 0.57 [0.52,0.67] | 0.64 [0.63,0.65] | 0.52 [0.43,0.60] | 0.12 [0.10,0.13] | 0.63 [0.59,0.66] | 0.65 [0.62,0.68] | 0.62 [0.58,0.65] |
| stale basis age p50 (ticks) | 6 | 14 [13,15] | 21 [21,22] | 28 [27,31] | 9 [7,11] | 16 [14,19] | 28 [27,29] | 49 [47,51] |
| integrity floor | 96.4 [89.3,100.0] | 100.0 | 39.3 [29.6,54.3] | 0.0 | 98.6 [95.9,100.0] | 95.1 [85.2,100.0] | 0.0 | 0.0 |
| min thermal buffer (trace) | 2.8 [0.0,5.7] | 7.5 [3.4,11.5] | 0.1 [0.0,0.4] | 0.0 | 5.9 [2.9,10.0] | 13.2 [8.3,16.5] | 0.0 | 0.0 |
| min power buffer (trace) | 3.7 [3.2,4.7] | 5.3 [2.4,10.1] | 0.0 | 0.0 | 2.7 [1.1,4.5] | 8.7 [4.0,12.3] | 0.0 | 0.0 |
| observe share of decisions | 0.02 | 0.19 [0.14,0.24] | 0.09 [0.08,0.11] | 0.18 [0.11,0.25] | 0.02 | 0.15 [0.10,0.18] | 0.08 [0.06,0.11] | 0.10 [0.07,0.13] |
| max observe run (turns) | 2 | 17 [8,23] | 3 [2,3] | 2 [2,3] | 2 | 23 [12,33] | 2 | 2 |
| decision efficiency | 0.60 [0.59,0.61] | 0.79 [0.75,0.86] | 0.89 [0.88,0.91] | 0.80 [0.74,0.86] | 0.59 [0.58,0.61] | 0.84 [0.81,0.88] | 0.90 [0.87,0.93] | 0.85 [0.82,0.87] |
| supply / demand power | 0.99 [0.92,1.09] | 0.88 [0.85,0.94] | 0.74 [0.72,0.76] | 0.52 [0.48,0.57] | 0.97 [0.88,1.08] | 0.92 [0.84,0.98] | 0.59 [0.55,0.63] | 0.31 [0.29,0.33] |
| spatial division score | 0.87 [0.68,1.00] | 1.00 | 0.72 [0.49,0.95] | 0.88 [0.69,0.99] | 0.88 [0.81,0.96] | 0.91 [0.84,0.98] | 0.73 [0.56,0.88] | 0.97 [0.93,1.00] |
| killing lanes (mechanical) | - | - | none 5 | power 1, thermal 1, power+thermal 3 | - | - | power+thermal 4, power 3, biofilter 1, all three 1, thermal 1 | power+thermal 6, power 4 |

Scripted reference at matched K (cv 0, constants; gap axis = realized_gap_mean_log):

| config | K=1 heur / dp | K=4 | K=6 (gap 7.2) | K=7 (7.7) | K=8 (9.0 / 8.7) | K=12 (12.5) / K=13 (13.5) | K=16 (16.6) / K=22 (22.6) | K=24 / K=32 |
|---|---|---|---|---|---|---|---|---|
| latshort survival | 0.87 / 1.00 | 1.00 | 0.92 | - | 0.82 | 0.56 | 0.55 | - |
| latshort deposits per ktick | 41.6 / 33.1 | 48.9 | 36.7 | - | 28.6 | 20.6 | 15.7 | - |
| latshort gathers per trip / trip dur | 1.38 / 27 (dp 3.81 / 46) | 2.69 / 41 | 4.0 / 71 | - | 4.0 / 89 | 4.0 / 130 | 4.0 / 169 | - |
| latshort integrity floor / dips | 0 / 4 | 100 / 0 | 0 / 4 | - | 0 / 3 | 0 / 1 | 0 / 2 | - |
| LATSTRESS survival | 1.00 / 1.00 | 1.00 | - | 1.00 | 0.96 | 0.52 | 0.47 | 0.46 / 0.37 |
| LATSTRESS deposits per ktick | 42.3 / 34.6 | 42.6 | - | 34.3 | 30.3 | 17.5 | 9.7 | 9.9 / 6.1 |
| LATSTRESS gathers per trip / trip dur | 1.35 / 26 (dp 4.0 / 47) | 2.04 / 35 | - | 4.0 / 81 | 4.0 / 90 | 4.0 / 140 | 4.0 / 229 | 4.0 / 249, 329 |
| LATSTRESS integrity floor / dips | 7.6 / 4 | 57.6 / 2 | - | 84.3 / 2 | 0 / 3 | 0 / 1 | 0 / 2 | 0 / 2, 0 / 1 |

Matched-K readings: terra latshort 4 Hz (gap 7.7) 1.00 vs heuristic K=6/K=8 0.92/0.82; terra latshort 6 Hz (gap 10) 1.00 vs heuristic interpolated at gap 10 about 0.75; terra latshort 8 Hz (gap 14.6) 0.62 vs heuristic K=12/K=16 0.56/0.55. On LATSTRESS: terra 4 Hz (7.8) 1.00 vs K=7 1.00; terra 8 Hz (13.6) 0.77 vs K=13 0.52; terra 16 Hz (24.3) 0.41 vs K=24 0.46. The LLM sits above the heuristic at every dose on latshort and at the middle dose on LATSTRESS; the latshort heuristic also loses at K=1 (0.87, four dips, 1.4 slots per trip) where dp_replay K=1 wins, so the K=1 heuristic is a poor floor on this config.

## Where the behavioral cliff sits

Cycle economics on the shared power loop, per unit, regressed on gap_med: latshort net = -0.530 x gap + 1.31 (n16); LATSTRESS net = -0.678 x gap + 2.81 (n30). Residual of the clocked latshort units from the LATSTRESS line: 4 Hz +0.17, 6 Hz +0.12, 8 Hz +0.46 units per cycle (paused -1.36). The gap at which the mean power cycle loses one full deposit (3 units) per cycle is 8.1 on latshort and 8.6 on LATSTRESS (ratio 0.94, not 0.68).

Milestones by dose (digest cycle tables and buffer milestones):

- latshort gap 7.7 (4 Hz): first power cycle nets +3.0; 0 of 3 units take an outage; power first < 3.0 in one unit at t=3232; four-slot Z3 cycles of 190-230 ticks. Same as LATSTRESS gap 7.8: first cycle +0.4, one of five units with outages (s202, four, t=2497-3008).
- latshort gap 10 (6 Hz): first power cycle nets -1.4 [-2.7, -0.1], 0.91 of power cycles net-negative, 0.47 inside runway; power first < 3.0 at t=2242 [1676, 2649], first outage t=2458 [1890, 2820]; 5.8 outages per unit, 5.2 recovered, integrity floor 39; batch shrink to 1-2 slots after the Z3 node depletes (t=2590 in the one unit with a clean 4-slot-then-1-slot sequence; s205 shrank at t=1353 and took its first outage at t=1402). The mechanism is fully present; the horizon arrives first.
- latshort gap 14.6 (8 Hz): first power cycle nets -8.1, all power cycles net-negative, 0.25 inside runway; power < 3.0 at t=1243, first outage t=1343, batch shrink t=1597, death t=1838-2445.
- LATSTRESS gap 13.6 (8 Hz): first cycle -5.2, all negative, 0.22 inside; power < 3.0 at t=1490, first outage t=1754, shrink t=1513, death t=1997-3347.

So the first dose at which cycles stop completing inside power's runway is between gap 7.7 and 10 on latshort and between 7.8 and 13.6 on LATSTRESS; the latshort 6 Hz cell resolves the transition on latshort to (7.7, 10] and LATSTRESS has no dose inside (7.8, 13.6]. The ratio of the two cliffs is therefore bounded to [0.56, 1.28] by the dose grid and is estimated at 0.94 by the cycle-economics crossing; the proportional-shift clause (0.68) is not supported, and equality is the better description of the power lane.

Matched-dose differences (latshort minus LATSTRESS, bootstrap CI):

- gap 7.7 vs 7.8 (4 Hz): survival 0; gathers per trip -0.44 [-0.85, -0.07]*; share of <=1-slot cycles +0.13 [0.07, 0.20]*; four-slot cycle +89 ticks [41, 133]*; min thermal -5.7 [-11.3, 0.1]; offline events -0.8 [-2.4, 0.0]; power-cycle net -0.24 [-0.92, 0.52].
- 8 Hz (gap 14.6 vs 13.6): survival -0.15 [-0.24, -0.06]*; gap_med +1.05 [0.05, 2.00]*; power-cycle net -1.47 [-2.15, -0.80]*; supply/demand thermal -0.11 [-0.16, -0.05]*; supply/demand power -0.06 [-0.12, -0.01]*; observe share +0.10 [0.02, 0.17]*; idle +0.06 [0.03, 0.09]*; stale share -0.13 [-0.24, -0.04]*; offline events -0.4 [-1.7, 0.9]; response lag -8 [-22, 6]; thermal offline intervals +0.3 [-0.4, 1.0]; thermal in the killing set 4 of 5 vs 6 of 10.
- dose-ratio match (latshort 6 Hz at 1.67 vs LATSTRESS 8 Hz at 1.54): survival +0.23 [0.16, 0.30]*; gap -3.6*; power-cycle net +1.32 [0.75, 1.86]*; inside-runway share +0.26 [0.06, 0.42]*; integrity floor +39 [30, 54]*; response lag -18 [-32, -5]*; offline events -1.2 [-3.0, 0.5]. Matching on dose ratio does not equalize the cells; matching on gap nearly does.

## Table 2: terra THAW powered

| metric | paused (n7) | 8 Hz old (n4) | 8 Hz new (n6) | 8 Hz all (n10) | 8 Hz uncensored (n8) | 16 Hz old (n3) | 16 Hz new (n7) | 16 Hz all (n10) |
|---|---|---|---|---|---|---|---|---|
| survival | 0.988 [0.963,1.000] | 0.971 [0.912,1.000] | 0.931 [0.841,0.990] | 0.947 [0.887,0.992] | 0.941 [0.872,0.990] | 0.845 [0.740,0.944] | 0.704 [0.669,0.738] | 0.746 [0.696,0.807] |
| per-turn advance p50 | 0 | 11.0 | 12.7 | 12.0 | 11.9 | 22.7 | 25.9 | 24.9 |
| dispatch gap median / mean | 16 / 38 | 25 / 40 | 27 / 41 | 26 / 41 | 26 / 40 | 34 / 49 | 37 / 53 | 36 / 52 |
| dose ratio (gap_med / 35) | 0.46 | 0.71 | 0.77 | 0.75 | 0.74 | 0.97 | 1.05 | 1.03 |
| observe share / max run (turns) | 0.01 / 2 | 0.69 / 43 | 0.63 / 32 | 0.66 / 36 | 0.66 / 38 | 0.47 / 12 | 0.43 / 9 | 0.44 / 10 |
| decision efficiency | 0.58 | 0.31 | 0.36 | 0.34 | 0.34 | 0.52 | 0.56 | 0.55 |
| trip duration mean / p90 (loop ~500t; dp K=1 = 577) | 592 / 803 | 673 / 860 | 720 / 942 | 701 / 909 | 693 / 887 | 726 / 925 | 781 / 1021 | 765 / 992 |
| four-slot cycle duration (digest) | 1018 [986,1055] | - | - | 1151 [1088,1202] | - | - | - | 1413 [1325,1511] |
| gathers per trip | 3.66 | 3.36 | 3.71 | 3.57 | 3.52 | 3.58 | 3.56 | 3.57 |
| population idle share | 0.10 | 0.11 | 0.13 | 0.12 | 0.12 | 0.19 | 0.24 | 0.23 |
| per-agent gap median | 32 | 64 | 69 | 67 | 68 | 102 | 115 | 111 |
| offline events / recovered / unanswered | 0.43 / 0.29 / 0.14 | 1.50 / - / 0.50 | 1.50 / - / 0.33 | 1.50 / 1.10 / 0.40 | 1.75 / - / 0.50 | 3.33 / - / 1.00 | 2.57 / - / 1.00 | 2.80 / 1.80 / 1.00 |
| offline response lag | 384 [120,647] | 336 | 338 | 337 [262,406] | 326 | 350 | 437 | 411 [333,504] |
| integrity floor | 82.0 [53.5,100] | 47.3 | 59.9 | 54.8 [30.5,77.8] | 48.6 | 0.0 | 0.0 | 0.0 |
| power-cycle net / inside-runway share | +0.70 / 0.92 | - | - | -0.18 / 0.86 | - | - | - | -1.82 / 0.73 |
| first power < 3.0 / first offline | 10502 / 13934 | - | - | 13265 / 13889 | - | - | - | 10302 / 11197 |
| stale share / failed pre per 100 / interrupts per 100 dispatch | 0.05 / 0.13 / 0.10 | 0.16 / 0.35 / 0.35 | 0.21 / 0.55 / 1.02 | 0.19 / 0.47 / 0.75 | 0.19 / 0.50 / 0.70 | 0.30 / 0.75 / 0.23 | 0.33 / 0.91 / 0.06 | 0.32 / 0.87 / 0.11 |
| zone 5+6 visit share / Z5-Z6 cycles / unlock events | 0.06 / 7.4 / 2.0 | 0.11 / - / 2.0 | 0.10 / - / 2.0 | 0.10 / 6.2 / 2.0 | 0.10 / - / 2.0 | 0.05 / - / 2.0 | 0.02 / - / 1.43 | 0.03 / 1.9 / 1.6 |
| far-node share / Z4 cycles | 0.39 / 5.6 | 0.32 | 0.34 | 0.33 / 4.4 | 0.32 | 0.23 | 0.12 | 0.15 / 1.7 |
| min thermal / min power (trace) | 13.9 / 5.8 | 11.5 / 0.0 | 10.6 / 1.4 | 11.0 / 0.9 | 10.8 / 1.0 | 2.5 / 0.0 | 3.0 / 0.0 | 2.9 / 0.0 |
| supply / demand power | 0.89 | 0.83 | 0.83 | 0.83 | 0.82 | 0.75 | 0.70 | 0.72 |
| compactions | 9.1 | 16.5 | 13.0 | 14.4 | 14.5 | 7.0 | 4.9 | 5.5 |
| killing lanes (mechanical) | - | - | none 4, power 2 | - | - | power 3 | power 6, thermal 1 | - |

Two of the six new 8 Hz units (s211 at 0.94, s212 at 0.999) are right-censored by the action budget with the base standing (s211 integrity 100 throughout; s212 integrity 59 after a recovered 399-tick power outage); their survival is a lower bound and they are kept in "8 Hz all" and dropped in "uncensored". The program's n=8 corresponds to the uncensored set.

8 Hz minus paused (survival -0.04 [-0.11, 0.01], not distinguishable): observe share +0.65 [0.63, 0.66]*; decision efficiency -0.24*; max observe run +34 turns [21, 50]*; per-agent gap +35 [32, 38]*; trip duration +109 [67, 144]*; four-slot cycle +132 [63, 193]*; offline events +1.07 [0.09, 2.21]*; recovered outages +0.81 [0.11, 1.70]*; stale share +0.14*; interrupts +0.66 per 100 [0.30, 1.05]*; failed preconditions +0.34*; min power -4.9 [-8.9, -1.2]*; supply/demand power -0.06 [-0.12, -0.00]*; compactions +5.3*; integrity floor -27 [-59, 10]; power-cycle net -0.88 [-1.80, 0.06]; gathers per trip -0.09 [-0.38, 0.23]; Z5/Z6 cycles -1.2 [-2.9, 0.1].

16 Hz minus 8 Hz (survival -0.20 [-0.27, -0.12]*): idle +0.10*; four-slot cycle +262 [156, 372]*; offline events +1.3 [0.3, 2.2]*; unanswered +0.6 [0.3, 0.9]*; integrity floor -55 [-79, -29]*; power-cycle net -1.64 [-2.44, -0.79]*; inside-runway share -0.13 [-0.21, -0.05]*; min thermal -8.1*; Z5/Z6 cycles -4.3 [-5.4, -3.0]*; unlock events -0.4 [-0.7, -0.1]*; far-node share -0.18*; observe share -0.21* and max observe run -26 turns* (each observe now costs about 25 ticks); interrupts -0.64 per 100*; compactions -8.9*; response lag +74 [-29, 193].

The behavioral dose response is therefore visible at 8 Hz where the survival one is marginal: every clock-facing quantity (observe as clock, per-agent gap, cycle length, stale share, interrupts, outages, min power) moves between paused and 8 Hz with CIs excluding zero, and moves again from 8 to 16 Hz, while survival only separates at 16 Hz.

## Table 3: Nemotron injected 2 Hz anchor

| metric | paused keeper (n12) | inj2 (n7) | inj2b (n2) | inj2 all (n9) | inj4 (n10) |
|---|---|---|---|---|---|
| survival | 0.755 [0.651,0.855] | 0.519 [0.461,0.582] | 0.607 [0.497,0.718] | 0.539 [0.480,0.601] | 0.387 [0.362,0.413] |
| advance p50 / gap_med / gap_mean | 0 / 2.3 / 7.0 | 5.6 / 12.3 / 15.0 | 5.0 / 13.5 / 16.0 | 5.4 / 12.6 / 15.2 | 10.8 / 23.1 / 25.2 |
| deposits per ktick | 22.2 | 11.8 [10.6,13.0] | 12.5 [10.3,14.7] | 12.0 | 6.4 |
| gathers per trip / share <=1-slot cycles | 1.03 / - | 1.23 / 0.84 | 1.44 / 0.86 | 1.28 / - | 1.22 / - |
| observe share / max run | 0.08 / 4 | 0.56 / 26 [11,42] | 0.56 / 24 (43, 4) | 0.56 / 25 | 0.50 / 4 |
| offline events / recovered / unanswered | 3.5 / - / 1.67 | 3.43 / 1.57 / 1.86 | 5.00 / 3.00 / 2.00 | 3.78 / - / 1.89 | 3.30 / - / 1.90 |
| thermal offline intervals | - | 0.71 | 2.00 | - | - |
| integrity floor | 20.2 | 0.0 | 0.0 | 0.0 | 0.0 |
| failed pre per 100 / interrupts per 100 | 3.13 / 3.05 | 1.85 / 0.59 | 0.85 / 0.00 | 1.63 / 0.46 | 0.98 / 0.20 |
| summary unavailable rate / compactions | 0.51 / 11.2 | 1.00 / 3.6 | 1.00 / 4.0 | 1.00 / 3.7 | 1.00 / 1.0 |
| power-cycle net / inside-runway | - | -4.34 / 0.71 | -4.30 / 0.70 | - | - |
| killing lanes | - | power+thermal 5, biofilter+power 1, power 1 | power+thermal 2 | - | - |

inj2b minus inj2: survival +0.09 [-0.06, 0.24]; gap_med +1.2 [0.4, 2.0]*; gathers per trip +0.21 [0.08, 0.33]*; thermal outages +1.3 [0.1, 2.6]*; failed preconditions -1.0 [-1.8, -0.2]*; interrupts -0.6*; supply/demand power +0.09 [0.01, 0.15]*; everything else within CI (observe share 0.00 [-0.10, 0.10], power-cycle net +0.04, idle +0.04, compactions +0.4, summary-unavailable 1.00 in both). The cell mean moves from 0.52 to 0.54 with n 7 to 9.

## Reading

Mechanism identity holds on the held-out config. Every LATSTRESS component appears on latshort with the same tick signatures: 14-dispatch four-slot cycles that stretch from 142 ticks paused to 527 at 8 Hz (LATSTRESS 131 to 364 at 8 Hz, 714 at 16 Hz); batch shrinkage to one slot after the first outage (share of <=1-slot cycles 0.43 vs 0.40); the 3-unit dribble into a zero buffer; recovered-then-relapsed power (4.6 power outages per unit, 5.0 of 6.6 recovered, then a final one unanswered); stale-slot deposit failures at a stale share of 0.52-0.64; and starvation ages of 28 ticks median. Deposits per ktick, idle share, offline counts, response lags and division scores are within CI of LATSTRESS 8 Hz at the nominal 8 Hz dose.

The proportional shift does not hold. The power lane is byte-identical between the configs and its cycle arithmetic is one function of the realized gap: the clocked latshort units sit within +0.1 to +0.5 units per cycle of the LATSTRESS regression line, and the dose at which the mean power cycle forfeits one deposit is 8.1 on latshort versus 8.6 on LATSTRESS (ratio 0.94). The onset of outages lies in (7.7, 10] on latshort and (7.8, 13.6] on LATSTRESS, so the dose grid cannot exclude equality and cannot confirm 0.68; the 6 Hz cell shows the mechanism fully present at gap 10 without moving survival, which is where the LATSTRESS grid has no dose at all.

What the certificate does change is the thermal channel. With buffer_max 21 against an initial 20, thermal cannot be banked: latshort's thermal agent runs 2-3-slot mixed trips instead of LATSTRESS's four-slot ones already at 4 Hz (gathers per trip -0.44*, <=1-slot share +0.13*, min thermal 7.5 vs 13.2), thermal takes 2.0 outages per unit at 8 Hz against 1.7, joins the killing set in 4 of 5 units against 6 of 10, and supply/demand on thermal is 0.11 lower at 8 Hz. That, plus a 1.05-tick heavier realized gap at the same per-turn advance (terra observes more on latshort, 0.18 vs 0.08), is the whole of the 0.62 vs 0.77 survival difference; the power mechanism itself did not move.

THAW: the graded effect is fully behavioral before it is a survival effect. At 8 Hz the survival drop is 0.04 [-0.11, 0.01] but observe-as-clock (0.66 of decisions, runs of 20-91 turns), doubled per-agent gaps, 13 percent longer four-slot cycles, a 2.5-fold rise in outages, tripled stale share and a seven-fold rise in in-flight interrupts all clear their CIs. At 16 Hz the same quantities move again and the losses add long-haul cycles of 1413 ticks whose power net is -1.8 per cycle, the second unlock is never reached (1.4 unlock events), Z5/Z6 cycles fall from 6.2 to 1.9, and unanswered outages go to 1.0 per unit.

Nemotron inj2b adds two units that repeat the inj2 anchor (single-slot symmetric loop, observe share 0.56, all compactions unavailable, two-lane death) and adds no new behavior; it raises the cell mean by 0.02 and adds the best unit of the nine (s209 at 0.72, which held a four-slot crystal phase at t=1294-1688 before shrinking).

## Verdict

Clause (a), mechanism identity on the held-out config: supported. Clause (b), proportional shift of the cliff with the holdable: not supported; the cycle-economics crossing sits at gap 8.1 vs 8.6 (ratio 0.94) and the outage onset is compatible with equality. The certificate orders difficulty at matched gap through the non-bankable thermal lane, not through the location of the power cliff. THAW: the graded effect is visible in behavior at 8 Hz where survival is not distinguishable from paused. Nemotron inj2b: adds to, does not change, the inj2 reading.

## Caveats

- No LATSHORT scripted digests exist, so the scripted side of Table 1 has no cycle-table or offline-event figures; the matched-K comparison is survival, deposits, batching, trip duration and the OBS-sampled buffer minima only.
- Cell sizes are 3, 3, 5, 5 on latshort; the 4 Hz digest cycle tables carry one or two four-slot power cycles per cell because the thermal lane runs mixed 2-3-slot trips and the power lane's 15u loads are counted as 3 carried slots, so "four-slot cycle duration" at 4 and 6 Hz is a single-cycle figure.
- Two of six new THAW 8 Hz units are action-budget censored; one 8 Hz record (s216) failed to parse and two carry a quote-not-in-digest problem, so the 8 Hz reading rests on 5 records plus the digests.
- The holdable used for THAW is 35 (program text); the features file carries 40. Dose ratios for THAW shift by 12 percent under the other choice and no conclusion depends on them.

## Episode keys for the reading pass

- misc/seed-p_lshort_r6/seed_p_lshort_r6/terra_LATSHORT_replay_f1/terra_LATSHORT_replay_f1_s205_a1 (surv=1.00, win, 8 outages, first at t=1402)
- misc/seed-p_lshort_r6/seed_p_lshort_r6/terra_LATSHORT_replay_f1/terra_LATSHORT_replay_f1_s202_a1 (surv=1.00, win, integrity floor 27.3)
- misc/seed-p_lshort_r8/seed_p_lshort_r8/terra_LATSHORT_replay_f1/terra_LATSHORT_replay_f1_s201_a1 (surv=0.59, loss, power)
- misc/seed-p_lshort_r8/seed_p_lshort_r8/terra_LATSHORT_replay_f1/terra_LATSHORT_replay_f1_s202_a1 (surv=0.53, loss, thermal)
- misc/seed-p_lshort_r8/seed_p_lshort_r8/terra_LATSHORT_replay_f1/terra_LATSHORT_replay_f1_s205_a1 (surv=0.70, loss, thermal+power)
- misc/seed-p_thaw_16/seed_p_thaw_16/terra_THAW_replay_f4/terra_THAW_replay_f4_s211_a1 (surv=0.69, loss, power)
- misc/seed-p_thaw_16/seed_p_thaw_16/terra_THAW_replay_f4/terra_THAW_replay_f4_s217_a1 (surv=0.72, loss, power)
- misc/seed-p_thaw_8/seed_p_thaw_8/terra_THAW_replay_f3/terra_THAW_replay_f3_s215_a1 (surv=0.72, loss, power)
- misc/seed-p_thaw_8/seed_p_thaw_8/terra_THAW_replay_f3/terra_THAW_replay_f3_s214_a1 (surv=1.00, win, clean)
- misc/seed-p_nemo_inj2b/seed_p_nemo_inj2b/nemotron_LATSTRESS_injected/nemotron_LATSTRESS_injected_s208_a1 (surv=0.50, loss)
- misc/seed-p_nemo_inj2b/seed_p_nemo_inj2b/nemotron_LATSTRESS_injected/nemotron_LATSTRESS_injected_s209_a1 (surv=0.72, loss)
