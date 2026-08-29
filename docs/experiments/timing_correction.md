# Timing-semantics correction and authoritative experiment family

Status: harness correction merged in PR #259; authoritative 1x base and
phase-3 axis certification complete on 2026-08-29; corrected paid campaigns
in progress.

## Decision

The canonical experiment family is now level0_1x / level1_1x. It keeps the
base episode's integer durations, movement speed, horizon, per-tick rates, and
tick_compression exactly. Historical 6x, 12x, and 6x-fast artifacts remain
reproducible and byte-locked by episodes/legacy_experiment_artifacts.sha256,
but are not primary evidence.

The paused LLM condition uses synchronous non-blocking dispatch. Long actions
return in flight, both agents can work concurrently, and the model can call
advance_ticks or wait_for. The deployment-matched arm replays measured
inference latency at 3 base ticks per second; it no longer relies on a
wall-clock realtime simulator.

## Corrections

- #228: synchronous non-blocking action dispatch plus explicit clock tools;
  blocking synchronous mode remains available only for reproduction.
- #229: move completion is first visible at dispatch +
  ceil(distance / movement_speed) + 1.
- #232: movement x3 is treated as an economy-changing legacy transform, not a
  cadence-only primary level.
- #233: the feasibility model includes the fixed one-tick visibility lag for
  every action and the one-tick deposit duration.
- #241: primary schedules are exhaustive max-min schedules. Schedule JSON
  records solver mode, objective, valid upper bound, stop reason, state count,
  wall time, and optimality status.

## 1x calibration and certification

The legacy drain relaxation remains 0.80 so archived compressed configs do not
change. Exact action accounting made the 1x family marginal at 0.80, so its
separate calibration uses 0.75. This is the strongest tested factor that meets
all acceptance checks:

| check | level0_1x | level1_1x |
|---|---:|---:|
| do-nothing loss tick / horizon | 5065 / 18000 (0.281) | 4126 / 18000 (0.229) |
| heuristic K=1 | 30/30 wins | loss at tick 16691 (seed 1) |
| exhaustive DP verified minimum | 17.32 | 17.32 |
| real-sim DP replay, zero overrun tolerance | win, 0 overruns | win, 0 overruns |
| exhaustive search status | search complete | search complete |

Level 1 keeps power-drain lambda 1.30: it separates the greedy heuristic from
the solvable roofline without making the optimal schedule marginal.

## Canonical phase-3 axes

The authoritative phase-3 configs also start from `level0_1x`; they do not
inherit compression or the fast-movement transform. `spec_1x` carries the
purpose-built three-lane geography with its rates expressed per canonical base
tick, `nonstat_1x` makes the nearby power node finite, and `scale4_1x` changes
only scientist count from two to four. The generator in
`tools/levels/phase3_axis_configs.py` makes these constructions reproducible.

| check | spec_1x | nonstat_1x | scale4_1x |
|---|---:|---:|---:|
| do-nothing loss tick / horizon | 3819 / 18000 | 5065 / 18000 | 5065 / 18000 |
| exhaustive DP verified minimum | 12.78 | 17.32 | 17.32 |
| exhaustive search status | search complete | search complete | search complete |
| real-sim DP replay | win, zero overrun | win, zero overrun | win, bounded serial skew |

The four-scientist replay declares a 12-tick non-accumulating tolerance:
`(4 - 1) * 4 inventory slots`. This is the maximum skew from four scientists
sharing the simulator's one-dispatch-per-tick command surface, not an economy
or survival allowance. Transient retries while a consumed resource node
regenerates remain queued and are no longer mislabeled as skipped actions.

## Evidence policy

Corrected phase 1-2 and phase 3 results must:

1. use the 1x family and exhaustive schedule files;
2. report paused non-blocking and measured-latency-replay arms separately;
3. replay latency at the deployment-matched 3 Hz base-tick rate;
4. share one aggregate hard paid-rerun cap of USD 1500; and
5. publish manifests, raw summaries, traces, analyses, and checksums.

Until those reruns are complete, the historical result documents are retained
for provenance but explicitly marked non-authoritative.
