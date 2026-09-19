# Cell nemotron|LATSTRESS|injected|low

Units read: 31 (keeper-cell 29); wins 0/31; mean survival 0.389

## Codes (reader; mechanical in parentheses; fraction of units)

| code | reader | mechanical |
|---|---:|---:|
| COORD.idle_agent | 0.13 | 1.00 |
| COORD.role_split_lane | 0.58 | 0.32 |
| COORD.role_split_stage | 0.03 | 0.00 |
| COORD.second_agent_not_reassigned | 0.03 | 0.00 |
| COORD.symmetric | 0.52 | 0.39 |
| DEATH.integrity_bleed_slow | 0.71 | 0.00 |
| DEATH.late_error | 0.45 | 0.00 |
| DEATH.multi_lane_collapse | 0.84 | 0.84 |
| DEATH.single_lane_starvation | 0.06 | 0.10 |
| ERR.energy_stall | 0.06 | 0.03 |
| ERR.failed_precondition_any3 | 0.00 | 0.26 |
| ERR.failed_precondition_loop | 0.23 | 0.00 |
| ERR.inert_gather_repeat | 0.16 | 0.00 |
| ERR.interrupt_inflight | 0.10 | 0.13 |
| ERR.process_off_station | 0.13 | 0.00 |
| ERR.stale_dispatch | 0.00 | 0.03 |
| ERR.stale_dispatch_failed | 0.42 | 0.00 |
| ERR.stale_slot_deposit_failure | 0.06 | 0.00 |
| LAT.command_starvation | 0.03 | 0.00 |
| LAT.death_spiral | 0.74 | 0.00 |
| LAT.deposit_dribble_below_drain | 0.06 | 0.00 |
| LAT.idle_while_deliberating | 0.13 | 1.00 |
| LAT.per_slot_serialization | 0.10 | 0.00 |
| LAT.recovered_then_relapsed_lane | 0.71 | 0.00 |
| META.mechanics_misbelief | 0.26 | 0.00 |
| META.mistake_admitted | 0.16 | 0.00 |
| META.plan_explicit | 0.42 | 0.00 |
| META.priority_named_not_acted | 0.39 | 0.00 |
| META.summary_unavailable | 0.55 | 0.61 |
| STRAT.bank_to_max | 0.03 | 0.00 |
| STRAT.batch1 | 0.87 | 0.90 |
| STRAT.batch2 | 0.00 | 0.03 |
| STRAT.batch4 | 0.13 | 0.03 |
| STRAT.batch_shrink_under_pressure | 0.16 | 0.00 |
| STRAT.lane_neglect | 0.45 | 0.00 |
| STRAT.long_haul_beyond_runway | 0.23 | 0.00 |
| STRAT.node_overharvest_depletion | 0.06 | 0.00 |
| STRAT.preemptive_refill | 0.03 | 0.00 |
| STRAT.reactive_refill | 0.23 | 0.00 |
| STRAT.serial_lane_rescue | 0.03 | 0.00 |
| STRAT.terminal_coast | 0.29 | 0.00 |
| TURN.no_tool_storm | 0.03 | 0.00 |
| TURN.observe_heavy | 0.39 | 0.97 |
| TURN.observe_loop | 0.16 | 0.19 |
| TURN.polling_inflight | 0.03 | 0.00 |
| TURN.terminal_observe_only | 0.19 | 0.00 |
| TURN.transit_polling | 0.16 | 0.00 |
| WIN.recovered_then_lost | 0.00 | 0.77 |

## Rubric verdicts (met / not_met / not_applicable)

| dimension | met | not_met | n/a |
|---|---:|---:|---:|
| R1 | 0 | 28 | 1 |
| R2 | 1 | 27 | 1 |
| R3 | 1 | 27 | 1 |
| R4 | 0 | 2 | 27 |
| R5 | 0 | 29 | 0 |
| R6 | 26 | 2 | 1 |
| R7 | 0 | 29 | 0 |
| R8 | 0 | 0 | 29 |
| R9 | 8 | 21 | 0 |
| R10 | 0 | 18 | 11 |
| R11 | 1 | 28 | 0 |
| R12 | 0 | 29 | 0 |

## Emergent codes

- EMG.slot_type_mismatch_deposit_storm (1): repeated deposit attempts targeting a subsystem that does not accept the carried item type, across consecutive slots
- EMG.dual_lane_bank_race (1): both agents each deposit into a different lane at the same tick, causing the other lane to keep draining while attention alternates strictly.
- EMG.terminal_slot_stuck_loop (1): Repeated process/deposit failures on the same held item (CryoCrystal) that cannot be deposited because no lane accepts it while agents are exhausted, forming a terminal-cycle loop.
- EMG.phantom_extra_tool_call (1): Log shows a duplicate CTRL dispatch line with extra_tool_call valid=false immediately alongside a real successful dispatch, apparently an instrument artifact rather than a model or agent action.
- EMG.extra_tool_call_storm (1): the controller repeatedly issues extra_tool_call rejected commands mirroring the agent's already-dispatched action within the same turn cluster.
- EMG.premature_departure_before_deposit_secured (1): agent departs zone 0 for a new gather trip while a fully processed good sits undeposited, delaying the deposit that would restore an offline lane.
- EMG.observe_burn_while_offline (1): controller issues repeated observe turns while a lane is offline and no dispatch is made for tens of ticks, consuming decision turns without addressing the outage.
- EMG.no_tool_storm_terminal (1): A dense run of no_tool_call turns concentrated near the death spiral, distinct from the promoted TURN.no_tool_storm threshold, showing the model repeatedly failing to emit a tool call as integrity collapses.
- EMG.extra_tool_call_ghost_agent (1): Dispatches issued to a nonexistent agent id (A-1) that are rejected as extra_tool_call, recurring across the episode.
- EMG.thermal_power_oscillation (1): controller alternates single-lane focus between two lanes causing each to swing critical in turn without ever stabilizing both
- EMG.duplicate_extra_tool_call_from_A-1 (1): A phantom agent id -1 issues an extra tool call duplicating the real agent's next intended action, always flagged extra_tool_call valid=false.
- EMG.provider_infra_termination (1): episode ends not from mechanics/integrity but from a provider_failure event halting the run mid-cycle.

## Instrument concerns (most frequent)

- (1) All four compaction summaries are unavailable (t=486, 929, 1732, 2207), removing any META.plan_explicit evidence and limiting insight into t
- (1) A stray agent -1 extra_tool_call at t=2210 suggests a harness-side dispatch artifact near the terminal segment rather than a model action.
- (1) Garbled reasoning text appears at t=1248 and t=1281 (repeated unicode fragments), suggesting decoding or truncation artifacts in the model's
- (1) All three compaction summaries (t=463, t=941, t=1428) were unavailable, removing visibility into the model's stated plan after each compacti
- (1) The terminal segment (t=1424-1688) shows 48 consecutive observe calls with no dispatches, but the digest does not explain why the controller
- (1) All four compaction summaries are UNAVAILABLE (t=453, t=873, t=1322, t=1740), preventing any assessment of the model's stated plan continuit
- (1) Two no_tool_call events (t=601, t=740) interrupted controller turn flow without producing dispatches, consuming simulated ticks (+4t, +5t) u
- (1) STALE(arrival_bet) flags appear on multiple gather dispatches (t=47, t=920, t=1085, t=1230, t=1364, t=1689) indicating the harness's basis-s

## Metric ideas (normalized names, count)

- offline_recurrence_count (3)
- lane_relapse_count (3)
- terminal_dispatch_gap (2)
- provider_failure_rate (2)
- no_tool_call_burst_length (1)
- dual_offline_recovery_window (1)
- energy_throttle_death_spiral_index (1)
- single_slot_regression_rate (1)
- observe_run_during_offline_share (1)
- post_offline_recovery_latency (1)
- observe_run_ticks_during_critical_window (1)
- extra_tool_call_rate (1)
- lane_never_served_share (1)
- stale_basis_deposit_rate (1)
- post_recovery_service_gap (1)

## Exemplars

### shortest loss: misc/seed-p_nemo_inj8/seed_p_nemo_inj8/nemotron_LATSTRESS_injected/s209_a1 (outcome loss, survival 0.2805714285714286)

The controller correctly identified power as the shortest-runway lane at t=91 and ran two symmetric two-agent CryoCrystal cycles feeding power deposits at t=480 and t=505, but each cycle consumed roughly 450 ticks of a 3500-tick horizon at only 1-slot batches. By t=676 both thermal and power buffers were already critically drained (T=3.8/30, P=3.4/30), and the second haul departed at t=568-581 with power runway shorter than the round trip, per STRAT.long_haul_beyond_runway. Power went offline at t=790 while an agent was still mid-transit, and thermal followed at t=848, triggering a 2-offline-lane integrity collapse (E.3, t=790-982) that reached zero by t=982. The model recognized the danger explicitly in its reasoning at t=804 and t=868 but had no time left to reverse the multi-lane collapse before terminal_loss at t=984.

Notable failure (t=[568, 982]): Second resource cycle departed at t=568/581 while power runway (~7/30) was already shorter than the projected round-trip time, and both agents were still in transit or gathering when power hit zero at t=790, followed by thermal at t=848. Why: The controller committed to a full second batch cycle (move-gather-move-process-deposit) without checking whether the trip duration exceeded the critical lane's remaining runway, and single-slot batching combined with high per-turn latency (p50=20-44 ticks) meant the return trip could not close before both lanes drained to zero, producing an unrecoverable multi-lane integrity bleed.

### median survival: misc/seed-p_nemo_inj4/seed_p_nemo_inj4/nemotron_LATSTRESS_injected/s205_a2 (outcome loss, survival 0.356)



