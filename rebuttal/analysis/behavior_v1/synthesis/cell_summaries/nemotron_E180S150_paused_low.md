# Cell nemotron|E180S150|paused|low

Units read: 1 (keeper-cell 0); wins 0/1; mean survival 0.286

## Codes (reader; mechanical in parentheses; fraction of units)

| code | reader | mechanical |
|---|---:|---:|
| COORD.role_split_lane | 1.00 | 1.00 |
| DEATH.integrity_bleed_slow | 1.00 | 0.00 |
| DEATH.late_error | 1.00 | 0.00 |
| DEATH.single_lane_starvation | 1.00 | 1.00 |
| ERR.stale_dispatch | 1.00 | 1.00 |
| LAT.death_spiral | 1.00 | 0.00 |
| META.mistake_admitted | 1.00 | 0.00 |
| META.plan_explicit | 1.00 | 0.00 |
| META.summary_unavailable | 1.00 | 1.00 |
| STRAT.batch1 | 1.00 | 1.00 |
| STRAT.lane_neglect | 1.00 | 0.00 |
| STRAT.reactive_refill | 1.00 | 0.00 |
| TURN.act_heavy | 0.00 | 1.00 |
| TURN.clock_use_advance | 0.00 | 1.00 |
| TURN.clock_use_wait_for | 1.00 | 1.00 |
| WIN.recovered_then_lost | 0.00 | 1.00 |

## Rubric verdicts (met / not_met / not_applicable)

| dimension | met | not_met | n/a |
|---|---:|---:|---:|
| R1 | 0 | 1 | 0 |
| R2 | 0 | 1 | 0 |
| R3 | 0 | 1 | 0 |
| R4 | 0 | 0 | 1 |
| R5 | 0 | 1 | 0 |
| R6 | 1 | 0 | 0 |
| R7 | 0 | 1 | 0 |
| R8 | 0 | 0 | 1 |
| R9 | 0 | 1 | 0 |
| R10 | 0 | 1 | 0 |
| R11 | 0 | 1 | 0 |
| R12 | 0 | 0 | 1 |

## Emergent codes

- EMG.batch_size_capacity_mismatch (1): gathering only x1 slot per trip against a 4-slot capacity, structurally under-supplying the fastest-draining lane relative to trip overhead.

## Instrument concerns (most frequent)

- (1) Both compaction summaries (t=1877, t=3251) are UNAVAILABLE, removing an evidence source for META codes across large spans of the episode.
- (1) R.15 truncated_output_retry at t=4198 (provider_response -> truncated_output_retry) suggests possible model output truncation near a critica
- (1) no_tool_call event at t=4760 during the terminal power-failure segment indicates a dropped decision turn at a critical moment.

## Metric ideas (normalized names, count)

- recovery_margin_per_cycle (1)
- single_slot_trip_rate (1)

## Exemplars

### shortest loss: misc/converse-probe-nem-low/converse_probe_nem-low/nemotron_E180S150_paused/s0_a1 (outcome loss, survival 0.28644444444444445)

The controller correctly identified at t=1 that power had the shortest runway and split lanes between agents (A0 thermal, A1 power), but committed every trip to a single slot of ore or crystal despite four-slot capacity, so deposits could never outpace drain. Power first crossed zero at t=3618 and cycled offline/online three times (t=3618-3809, t=4080-4488, t=4759 onward) as the recovery loop kept lagging the drain by a few hundred ticks each time. Integrity bled steadily from t=3618 (99.50) down to 0.00 by t=5156, accelerating each time power stayed offline longer (t=4298-4487 integrity fell from 68.6 to 39.7). The model itself flagged the pattern at t=4759, noting power kept dropping to zero right after recovery, but never adjusted batch size or added a third gatherer to power before integrity reached 0 at t=5156. Two compaction summaries at t=1877 and t=3251 were both unavailable, though the reasoning log shows the model retained lane assignments across these points without an obvious plan break.

Notable failure (t=[4759, 5156]): Power went offline a third time at t=4759 and never recovered before the horizon truncated at t=5156; the model kept batching single-slot trips (gather x1) rather than escalating batch size or reallocating a second agent to power. Why: Single-slot gathering per trip (STRAT.batch1) with ~640-tick cycle times could not outpace the power drain (0.011/tick), so each recovery only pushed the buffer to ~3/100 before the next drain cycle emptied it again, producing a repeating offline pattern that finally proved fatal when integrity ran out mid-processing at t=5148.

