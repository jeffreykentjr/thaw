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
advance_ticks or wait_for. The latency-replay arm replays measured inference
latency at a fixed base-tick-per-second rate; it no longer relies on a
wall-clock realtime simulator. See "Replay-rate decision (#275)" below for the
rate and its rationale.

## Replay-rate decision (#275)

Decision (2026-09-01): the forward corrected rerun replays measured latency at
2 Hz (2 base ticks per wall second). This supersedes the 3 Hz rate that
evidence-policy item 3 originally stated; that item is amended below.

Rationale:

- 2 Hz is a modeling choice for how much latency pressure the replay arm
  applies, not a match to a live deployment. The earlier "deployment-matched"
  justification rested on the OpenReward task specs. OpenReward is deprecated
  and is not a canonical target, so there is no deployment to match. Changing
  the deprecated specs to 3 Hz to rescue the label would be tuning the
  benchmark to fit the evidence, and is rejected.
- 2 Hz is the rate the reset-8 pilot already ran, so the pilot completes as
  preflight rather than being discarded to a 3 Hz re-pilot.
- The corrected phase 1-2 LLM campaign (corrected_phase12_1x_v1) was billed at
  3 Hz and is retained as the closed pre-#274 stratum. It is analyzed
  separately and never pooled with 2 Hz rows: the multi-run analyzer dedupes on
  (condition_id, seed) and would silently overwrite one rate's rows with the
  other's.

Code, docs, and constants are aligned to 2 Hz: run_level_matrix.py
DEFAULT_LLM_REPLAY_RATES = (2.0,) and this document. The mid-campaign 3 Hz
label introduced in #260 never carried a committed derivation; that gap is
recorded here rather than reconstructed after the fact.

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
3. replay latency at the deployment-matched 3 Hz base-tick rate; (amended
   2026-09-01, see below)
4. share one aggregate hard paid-rerun cap of USD 1500; and (amended
   2026-09-01, see below)
5. publish manifests, raw summaries, traces, analyses, and checksums.

Until those reruns are complete, the historical result documents are retained
for provenance but explicitly marked non-authoritative.

### Amendments to the evidence policy (2026-09-01)

Item 3 (replay rate). The forward corrected rerun replays at 2 Hz, not 3 Hz.
See "Replay-rate decision (#275)" above. The completed corrected phase 1-2 LLM
campaign remains billed at 3 Hz and is reported as a separate closed stratum;
the two rates are never pooled.

Item 4 (spend cap). The single USD 1500 corrected-rerun cap is spent and
retired. Cross-campaign spend accounting and the closing balance now live in
one authoritative record, docs/experiments/spend_ledger.md. The forward run is
governed by the fresh envelope declared there (owner-authorized 2026-09-01:
USD 1500 maximum total new spend, preflight and retries included; USD 1000 to
1500 target; the approximately USD 5000 full 80-episode matrix is not
authorized and remains deferred).
