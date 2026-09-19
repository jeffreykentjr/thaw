# Cell nemotron|E160S130B50|paused|low

Units read: 19 (keeper-cell 17); wins 0/19; mean survival 0.263

## Codes (reader; mechanical in parentheses; fraction of units)

| code | reader | mechanical |
|---|---:|---:|
| ADAPT.no_reassign | 0.05 | 0.00 |
| ADAPT.node_reassign_late | 0.05 | 0.00 |
| COORD.convergence | 0.16 | 0.00 |
| COORD.idle_agent | 0.42 | 0.37 |
| COORD.role_split_lane | 0.37 | 0.11 |
| COORD.role_split_stage | 0.05 | 0.00 |
| COORD.symmetric | 0.53 | 0.58 |
| DEATH.integrity_bleed_slow | 0.47 | 0.00 |
| DEATH.late_error | 0.58 | 0.00 |
| DEATH.multi_lane_collapse | 0.42 | 0.42 |
| DEATH.single_lane_starvation | 0.42 | 0.53 |
| EMG.process_before_return | 0.05 | 0.00 |
| ERR.energy_stall | 0.74 | 0.84 |
| ERR.exhaustion_retry_loop | 0.21 | 0.00 |
| ERR.failed_precondition_any3 | 0.00 | 0.37 |
| ERR.failed_precondition_loop | 0.42 | 0.00 |
| ERR.interrupt_inflight | 0.11 | 0.11 |
| ERR.process_off_station | 0.11 | 0.00 |
| ERR.route_commit_mistake | 0.16 | 0.00 |
| ERR.slot_misread | 0.26 | 0.00 |
| ERR.stale_dispatch | 0.32 | 0.00 |
| ERR.stale_dispatch_failed | 0.26 | 0.00 |
| LAT.death_spiral | 0.42 | 0.00 |
| LAT.idle_while_deliberating | 0.05 | 0.00 |
| META.mechanics_misbelief | 0.68 | 0.00 |
| META.mistake_admitted | 0.37 | 0.00 |
| META.plan_explicit | 0.84 | 0.00 |
| META.priority_named_not_acted | 0.21 | 0.00 |
| META.state_error | 0.16 | 0.00 |
| META.summary_unavailable | 0.47 | 0.47 |
| STRAT.batch1 | 0.79 | 1.00 |
| STRAT.batch4 | 0.05 | 0.00 |
| STRAT.batch_shrink_under_pressure | 0.11 | 0.00 |
| STRAT.energy_gated_dispatch | 0.11 | 0.00 |
| STRAT.lane_neglect | 0.58 | 0.00 |
| STRAT.long_haul_beyond_runway | 0.11 | 0.00 |
| STRAT.multi_lane_trip | 0.05 | 0.00 |
| STRAT.reactive_refill | 0.53 | 0.00 |
| STRAT.serial_lane_rescue | 0.05 | 0.00 |
| STRAT.single_lane_cycling | 0.16 | 0.00 |
| STRAT.stationary_coast | 0.11 | 0.00 |
| STRAT.symmetric_note_placeholder | 0.05 | 0.00 |
| STRAT.terminal_coast | 0.16 | 0.00 |
| TURN.act_heavy | 0.21 | 0.63 |
| TURN.clock_use_advance | 0.58 | 1.00 |
| TURN.clock_use_wait_for | 0.53 | 1.00 |
| TURN.observe_heavy | 0.16 | 0.00 |
| WIN.recovered_then_lost | 0.00 | 0.37 |

## Rubric verdicts (met / not_met / not_applicable)

| dimension | met | not_met | n/a |
|---|---:|---:|---:|
| R1 | 0 | 17 | 0 |
| R2 | 0 | 17 | 0 |
| R3 | 0 | 17 | 0 |
| R4 | 5 | 3 | 9 |
| R5 | 0 | 17 | 0 |
| R6 | 12 | 5 | 0 |
| R7 | 0 | 3 | 14 |
| R8 | 0 | 2 | 15 |
| R9 | 3 | 14 | 0 |
| R10 | 7 | 10 | 0 |
| R11 | 0 | 16 | 1 |
| R12 | 0 | 0 | 17 |

## Emergent codes

- EMG.no_tool_call_storm (2): a long run of consecutive no_tool_call turns (model replies without invoking any tool) burning turns without state change, distinct from the promoted no_tool_storm which requires five in one bin.
- EMG.garbled_reasoning_stall (1): controller reasoning devolves into repeated non-language filler tokens instead of a decision, consuming a turn without producing state change.
- EMG.exhaustion_process_starvation (1): an agent repeatedly attempts process while chronically exhausted from a long transit cycle, blocking that lane's deposits for the rest of the episode.
- EMG.simultaneous_process_race (1): Two dispatches target processing at the same station concurrently, causing one to interrupt the other.
- EMG.exhausted_state_clearing_loop (1): Controller repeatedly moves an exhausted agent to an adjacent zone believing this clears a stuck 'exhausted' state, rather than waiting for energy regeneration, burning many turns without progress.
- EMG.energy_misdiagnosis_spiral (1): Controller repeatedly attributes an agent's exhaustion-blocked actions to unrelated causes (paused sim not regenerating, unclear thresholds) and burns many wait/advance turns without resolving the block.
- EMG.output_corruption_during_crisis (1): Model reasoning text degenerates into repeated garbled/foreign-character strings during the terminal crisis window rather than producing coherent analysis.
- EMG.energy_death_spiral (1): Both agents become exhausted simultaneously and remain unable to act while integrity drains to zero, with the controller repeatedly issuing wait_for/advance_ticks that all fail with 'exhausted'.
- EMG.provider_output_truncation_death (1): episode terminates because repeated provider truncated_output_retry/failure events prevent further dispatch, not because of a mechanics-caused loss.
- EMG.single_lane_fixation (1): the controller deposits into only one lane throughout the episode despite two other lanes also draining, never processing anything for the other lanes
- EMG.energy_budget_blindness (1): The controller repeatedly dispatches agents on full round trips without accounting for energy regeneration, so agents arrive at the outpost exhausted and cannot process, stalling the pipeline.
- EMG.single_slot_pipeline (1): Every trip gathers exactly one slot (5 units) and deposits ~3 units, so per-trip yield sits far below the 4-slot batch the config's economy requires.

## Instrument concerns (most frequent)

- (1) All three compaction summaries are 'Summary unavailable.' (t=518, 1252, 3333), which removes the ability to verify plan continuity (R10) fro
- (1) The R.220 reasoning block at t=3558 is largely garbled non-English filler text, suggesting a model output pathology (context corruption or r
- (1) The digest's 'gather x1' consistently yields exactly 5u per trip, suggesting the gather action may fetch a fixed batch rather than a control
- (1) One no_tool_call event at t=1059 (E.2) shows the model replying without a tool call, a harness-adjacent effect worth separating from deliber
- (1) The STALE flag at t=204 (arrival_bet, age=201) fired on the very first gather dispatch, suggesting the basis-staleness mechanism may trigger
- (1) provider_response truncated_output_retry at t=3960 (E.9) may have affected the model's terminal-segment reasoning quality
- (1) no_tool_call event at t=2582 indicates a turn produced no dispatch, contributing to wasted decision economy even in a paused arm
- (1) Compaction at t=2036 (compaction #1) may have reset the model's attention toward power and away from thermal, but this cannot be confirmed w

## Metric ideas (normalized names, count)

- inert_action_share (2)
- batch_size_mean_per_agent (1)
- offline_recovery_duration (1)
- summary_unavailable_rate (1)
- exhaustion_blocked_deposit_ticks (1)
- lane_deposit_count_skew (1)
- exhaustion_recovery_lag (1)
- terminal_advance_ticks_share (1)
- exhausted_retry_turns (1)
- lane_priority_drift (1)
- exhaustion_stall_ticks (1)
- misdiagnosis_turn_count (1)
- simultaneous_exhaustion_span (1)
- failed_dispatch_run_length (1)
- no_tool_call_run_length (1)

## Exemplars

### shortest loss: misc/converse-probe-nem-low/converse_probe_nem-low/nemotron_E160S130B50_paused/s0_a1 (outcome loss, survival 0.2306111111111111)

The controller ran a clean two-lane split with A0 dedicated to thermal via zone 1 (t=2-936 through t=2676-3557) and A1 mostly on power via zone 4 (t=565-1882 onward), but batch size never exceeded 1 slot per trip across all ten cycles. Power's buffer crossed the 25% mark at t=1352 and 10% at t=2253, yet the controller kept single-unit trips going rather than escalating urgency, and power first went offline at t=2961 for 596 ticks before a brief recovery at t=3557. Integrity began bleeding at t=2961 and collapsed from 39.1 to 0.0 between t=3827 and t=4151 as power went offline a second time with no closing action, killing the run at t=4151. A near-terminal reasoning turn at t=3558 produced garbled filler text instead of a coherent decision, and three compactions (t=518, t=1252, t=3333) all returned 'Summary unavailable', denying the controller any persisted plan across resets.

Notable failure (t=[3827, 4151]): Power buffer hit zero again at t=3827 while both agents were mid-move/mid-gather, and integrity drained from 39.1 to 0.0 by t=4151 with no successful deposit closing the gap. Why: Single-slot gathering (batch1) on both lanes kept per-trip yield too low to outpace power's drain, and the controller's summaries at every compaction (t=518, 1252, 3333) were unavailable, so no persisted strategy adjustment (e.g., batching up or prioritizing power exclusively) was made before the second offline interval proved fatal.

### median survival: misc/seed-t1_nemo_econ/seed_t1_nemo_econ/nemotron_E160S130B50_paused/s206_a1 (outcome loss, survival 0.25316666666666665)

The controller opened with a correct runway analysis at t=1 ("Power has the shortest runway, so I should prioritize gathering CryoCrystal") and sent both agents to cryo zones, but every trip thereafter carried only one slot (A0 summary slots/trip={0: 1, 1: 5}), so the four deposits by t=2087 could not keep pace with the 0.0098/tick power drain. Two early process attempts were issued at the gather zone rather than the outpost (E.2 at t=244, E.3 at t=498), and each cost a full return leg; long clock-only spans followed, leaving both agents idle over 35 percent of the episode (A1 idle=1676t, 36.8%). From t=2088 both agents switched to GeothermalOre for thermal and never returned to power, so power fell below 10 percent at t=3117 and went offline at t=3633 while A1 was noop:exhausted. From t=3399 to t=3533 the controller burned nine turns poking an exhausted A1 with process and advance_ticks instead of sending the healthy A0 for cryo, and even after diagnosing the offline power lane correctly at t=4311 ("We need to get FuelRod to refill power buffer ASAP") it dispatched both agents to zone 1 for ore at t=4312-4313. Integrity bled from 92.1 at t=3636 to 0.0 by t=4557, both compaction summaries being unavailable (t=2289, t=4311).

Notable failure (t=[2088, 3633]): After the second power deposit at t=2086 both agents were switched to ore/thermal for four consecutive cycles, and no cryo trip was ever launched again; power crossed 10 percent at t=3117 and went offline at t=3633. Why: The controller monitored the lanes (it named power's short runway at t=1 and thermal's criticality at t=1882) but let a single-slot cadence and a full lane switch leave the binding lane unserved for over 1500 ticks, converting a recoverable deficit into the killing offline interval.

