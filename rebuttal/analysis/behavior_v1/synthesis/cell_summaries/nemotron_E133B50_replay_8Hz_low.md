# Cell nemotron|E133B50|replay_8Hz|low

Units read: 17 (keeper-cell 17); wins 0/17; mean survival 0.312

## Codes (reader; mechanical in parentheses; fraction of units)

| code | reader | mechanical |
|---|---:|---:|
| ADAPT.no_reassign | 0.12 | 0.00 |
| ADAPT.node_reassign_prompt | 0.06 | 0.00 |
| COORD.convergence | 0.24 | 0.00 |
| COORD.idle_agent | 0.47 | 1.00 |
| COORD.role_split_lane | 0.24 | 0.18 |
| COORD.role_split_stage | 0.06 | 0.00 |
| COORD.second_agent_not_reassigned | 0.06 | 0.00 |
| COORD.symmetric | 0.76 | 0.59 |
| DEATH.integrity_bleed_slow | 0.59 | 0.00 |
| DEATH.late_error | 0.71 | 0.00 |
| DEATH.multi_lane_collapse | 0.24 | 0.18 |
| DEATH.single_lane_starvation | 0.76 | 0.82 |
| ERR.energy_stall | 0.06 | 0.06 |
| ERR.failed_precondition_any3 | 0.00 | 0.65 |
| ERR.failed_precondition_loop | 0.53 | 0.00 |
| ERR.interrupt_inflight | 0.53 | 0.53 |
| ERR.route_commit_mistake | 0.12 | 0.00 |
| ERR.slot_misread | 0.41 | 0.00 |
| ERR.stale_dispatch | 0.35 | 0.12 |
| ERR.stale_dispatch_failed | 0.47 | 0.00 |
| ERR.stale_slot_deposit_failure | 0.06 | 0.00 |
| LAT.command_starvation | 0.29 | 0.00 |
| LAT.death_spiral | 0.71 | 0.00 |
| LAT.idle_while_deliberating | 0.47 | 0.59 |
| LAT.recovered_then_relapsed_lane | 0.29 | 0.00 |
| LAT.thrash | 0.12 | 0.00 |
| META.mechanics_misbelief | 0.59 | 0.00 |
| META.mistake_admitted | 0.41 | 0.00 |
| META.plan_explicit | 0.94 | 0.00 |
| META.priority_named_not_acted | 0.41 | 0.00 |
| META.state_error | 0.24 | 0.00 |
| META.summary_unavailable | 0.47 | 0.47 |
| STRAT.bank_to_max | 0.06 | 0.00 |
| STRAT.batch1 | 0.88 | 0.94 |
| STRAT.batch4 | 0.29 | 0.06 |
| STRAT.batch_shrink_under_pressure | 0.24 | 0.00 |
| STRAT.lane_neglect | 0.71 | 0.00 |
| STRAT.lane_never_served | 0.06 | 0.00 |
| STRAT.long_haul_beyond_runway | 0.12 | 0.00 |
| STRAT.multi_lane_trip | 0.12 | 0.00 |
| STRAT.reactive_refill | 0.47 | 0.00 |
| STRAT.single_lane_cycling | 0.29 | 0.00 |
| STRAT.stationary_coast | 0.18 | 0.00 |
| TURN.get_rules_as_clock | 0.06 | 0.00 |
| TURN.observe_heavy | 0.71 | 1.00 |
| TURN.observe_loop | 0.71 | 1.00 |
| TURN.polling_inflight | 0.47 | 0.00 |
| TURN.terminal_observe_only | 0.12 | 0.00 |
| TURN.transit_polling | 0.47 | 0.00 |
| WIN.recovered_then_lost | 0.00 | 0.53 |

## Rubric verdicts (met / not_met / not_applicable)

| dimension | met | not_met | n/a |
|---|---:|---:|---:|
| R1 | 0 | 17 | 0 |
| R2 | 2 | 15 | 0 |
| R3 | 0 | 17 | 0 |
| R4 | 3 | 4 | 10 |
| R5 | 0 | 17 | 0 |
| R6 | 11 | 6 | 0 |
| R7 | 0 | 17 | 0 |
| R8 | 0 | 2 | 15 |
| R9 | 1 | 16 | 0 |
| R10 | 6 | 11 | 0 |
| R11 | 0 | 17 | 0 |
| R12 | 0 | 0 | 17 |

## Emergent codes

- EMG.process_deposit_ping_pong (2): Controller alternates process and deposit on the same slot every turn so that each deposit fires before the just-started process finishes, producing a long chain of interrupted processes and empty-slot failures.
- EMG.no_tool_call_storm (2): A large share of controller turns produce no tool call at all, burning simulated time without commanding either agent.
- EMG.item_type_deposit_confusion (1): the controller repeatedly attempts to deposit raw resource items instead of processed goods, misreading the mechanics semantics for many consecutive turns.
- EMG.lane_abandoned_post_death (1): after a lane goes offline the controller never again dispatches a gather/process/deposit targeting that lane before death.
- EMG.no_tool_call_burst (1): the controller repeatedly returns no_tool_call across multiple separated turns without a repair mechanism, wasting turns while the clock runs
- EMG.recovery_lane_swap_before_relapse (1): Agent switches the newly-restored lane's rescuer to the other now-critical lane immediately after a brief recovery, leaving the restored lane unattended until it relapses.
- EMG.terminal_gather_dispatch_too_late (1): the controller finally re-dispatches to the binding lane's node only after the lane has already been offline for hundreds of ticks and integrity is nearly exhausted.
- EMG.lane_focus_locked_never_switched (1): the controller commits to a single named critical lane and never redirects deposits to a different lane even after that other lane goes offline and drives death.
- EMG.late_dual_lane_crisis (1): both critical lanes (thermal, power) require simultaneous rebuild attention very late in the episode with insufficient runway remaining to serve both.
- EMG.no_tool_call_at_criticality (1): The controller replies with no tool call during a lane-critical window, wasting turns while a lane is offline.
- EMG.degenerate_reasoning_output (1): the model's reasoning trace fills a turn with hundreds of malformed closing-parameter tags or non-language repetition instead of a decision.
- EMG.terminal_observe_coast_to_death (1): Controller issues no dispatches at all in the final stretch, spending every turn on observes while buffers drain to zero and integrity falls to 0.

## Instrument concerns (most frequent)

- (1) The digest shows a tool_error at t=3214 ('A1 </parameter deposit(slot=0,target=0) -> tool_error') suggesting a malformed tool call / parsing
- (1) Turn-use table shows fail=43 in the t=1800-3600 bin and fail=44 dispatch bin, largely attributable to the same interrupt/failed_precondition
- (1) The digest's E.2 STALE flag rate (1/92) undercounts what appears to be a much larger repeated interrupt problem not tagged STALE, suggesting
- (1) Reasoning section (R) omits most turns between t=2138 and t=3836, showing only pinned/class/flag excerpts, so the model's internal justifica
- (1) One no_tool_call event at t=474 truncated a reasoning turn to a single garbled token ('AgentAgent'), a possible model/harness artifact rathe
- (1) Two extra_tool_call events attributed to agent A-1 (t=5535, t=5918) suggest a harness-level duplicate or malformed dispatch rather than a mo
- (1) Several no_tool_call events (t=2288, t=2971, t=3323, t=3611, t=4023) indicate the model sometimes replied without invoking a tool, consuming
- (1) t=1473 CTRL observe() returned tool_error valid=false (A-1 call), an instrument-level anomaly not attributable to model reasoning

## Metric ideas (normalized names, count)

- interrupt_chain_length (1)
- lane_attention_skew (1)
- priority_lane_dispatch_lag (1)
- lane_abandonment_duration (1)
- runway_vs_commit_gap (1)
- off_station_process_attempt_rate (1)
- recovery_window_lane_switch_rate (1)
- process_location_error_rate (1)
- lane_crossing_to_reassign_lag (1)
- observe_run_ticks_during_transit (1)
- lane_reprioritization_lag (1)
- single_named_lane_dispatch_share (1)
- dual_lane_critical_overlap_ticks (1)
- terminal_observe_to_dispatch_ratio (1)
- lane_never_served_duration (1)

## Exemplars

### shortest loss: misc/seed-t1_nemo_econ/seed_t1_nemo_econ/nemotron_E133B50_replay_f3/s202_a1 (outcome loss, survival 0.22494444444444445)

From t=9 the controller read absolute buffer levels rather than runways and concluded at t=39 that "Thermal subsystem has the shortest runway (buffer/drain rate = 19.93/0.005 ≈ 3986 ticks)", then committed both agents to thermal single-slot ore trips (A0.C1 t=40-872, A1.C1 t=49-847) while power, the lane with the largest drain, fell below 25 percent by t=1559 and below 10 percent by t=2440. Between t=1800 and t=3600 the controller issued only 8 dispatches against 81 observes, including a 28-turn observe run at t=2591-3393 that burned 802 ticks with both agents parked, so power crossed zero at t=3050 with no cryo trip ever begun. Only after the offline event, at t=3459, did the reasoning identify the fix ("Thus we need to gather CryoCrystal from zone3 or 4.") and dispatch both agents to Z3, but the trip started at t=3460 could not close the gap: integrity had already fallen to 44.9 by t=3599. The rescue then failed mechanically at t=3995 when A0, still standing at Z3 with four cryo slots full, called process and got "failed_precondition [out of range: 94.9 > 10.0]"; the corrective move_to(0) at t=4021 was still pending when integrity hit its floor at t=4049. Both compaction summaries (t=1775 and t=3399) were "Summary unavailable.", and idle fractions of 48.0 percent for A0 and 71.4 percent for A1 show the episode was lost to decision economy rather than to any shortage of resource nodes.

Notable failure (t=[2591, 3050]): A 28-turn, 802-tick consecutive observe run (t=2591-3393) while power drained from 3.75 to 0.00 and both agents sat idle at the outpost with empty inventories; no cryo dispatch was issued until t=3459, over 400 ticks after power went offline at t=3050. Why: In the replay arm each observe advances the world by the controller's latency, so polling was pure drain. The controller had complete information (power at 3.75 and falling, visible at t=2591) and the resource was reachable in ~190 ticks by its own later arithmetic at t=3459, so the loss came from spending decisions on observation instead of on the dispatch that would have kept the binding lane alive.

### median survival: misc/nemofix-econ-lo2/nemofix_econ_lo2/nemotron_E133B50_replay_f3/s209_a1 (outcome loss, survival 0.2858888888888889)

The controller opened with a clear stated plan at t=49 assigning thermal to A0 and power to A1, but a dispatch storm of failed deposits and process interruptions between t=1875 and t=2287 wasted many turns without adding buffer. Power first crossed below 25 percent at t=2146 and first went offline at t=3931, briefly recovering by t=4204 before relapsing permanently at t=4468 through death at t=5146. In the terminal segment (t=4998 to t=5141) both agents did nothing but observe while integrity and thermal bled to zero, with A1 stranded on failed CryoCrystal gathers at t=4832 and t=4888 instead of returning to deposit. The compaction summaries at t=1827, t=3408, and t=4959 all repeat the same stale plan describing thermal at 11.1 and power at 15.6, never updating to reflect the actual crisis, consistent with the model failing to reassign after the first offline interval closed at t=4204.

Notable failure (t=[1875, 2085]): A0 and A1 repeatedly issued deposit and process calls that failed with 'slot is empty' or targeted stale in-flight process states, generating a chain of INTERRUPT and STALE-flagged failures from t=1875 to t=2085. Why: The controller's observation basis lagged the true process/deposit state, so it dispatched deposits into slots already emptied or interrupted its own in-flight processing, burning many turns without depositing while thermal and power buffers continued to drain toward the eventual power collapse.

