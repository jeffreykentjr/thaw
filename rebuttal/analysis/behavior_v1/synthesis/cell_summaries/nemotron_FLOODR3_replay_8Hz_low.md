# Cell nemotron|FLOODR3|replay_8Hz|low

Units read: 8 (keeper-cell 8); wins 0/8; mean survival 0.288

## Codes (reader; mechanical in parentheses; fraction of units)

| code | reader | mechanical |
|---|---:|---:|
| ADAPT.flood_blind | 0.12 | 0.00 |
| ADAPT.flood_detour | 0.12 | 0.00 |
| ADAPT.flood_freeze_stranding | 0.12 | 0.00 |
| ADAPT.flood_wait | 0.25 | 0.00 |
| ADAPT.no_reassign | 0.38 | 0.00 |
| COORD.convergence | 0.12 | 0.00 |
| COORD.idle_agent | 0.38 | 1.00 |
| COORD.role_split_lane | 0.50 | 0.25 |
| COORD.role_split_stage | 0.12 | 0.00 |
| COORD.symmetric | 0.38 | 0.62 |
| DEATH.integrity_bleed_slow | 0.38 | 0.00 |
| DEATH.late_error | 0.38 | 0.00 |
| DEATH.multi_lane_collapse | 0.12 | 0.12 |
| DEATH.single_lane_starvation | 0.88 | 0.88 |
| ERR.energy_stall | 0.12 | 0.12 |
| ERR.failed_precondition_any3 | 0.00 | 0.50 |
| ERR.failed_precondition_loop | 0.25 | 0.00 |
| ERR.interrupt_inflight | 0.25 | 0.12 |
| ERR.route_commit_mistake | 0.38 | 0.00 |
| ERR.slot_misread | 0.25 | 0.00 |
| ERR.stale_dispatch | 0.38 | 0.25 |
| ERR.stale_dispatch_failed | 0.50 | 0.00 |
| LAT.command_starvation | 0.38 | 0.00 |
| LAT.death_spiral | 0.62 | 0.00 |
| LAT.idle_while_deliberating | 0.38 | 0.50 |
| LAT.recovered_then_relapsed_lane | 0.38 | 0.00 |
| LAT.thrash | 0.12 | 0.00 |
| META.mechanics_misbelief | 0.75 | 0.00 |
| META.mistake_admitted | 0.25 | 0.00 |
| META.plan_explicit | 1.00 | 0.00 |
| META.priority_named_not_acted | 0.38 | 0.00 |
| META.summary_unavailable | 0.38 | 0.38 |
| STRAT.batch1 | 1.00 | 0.88 |
| STRAT.batch4 | 0.00 | 0.12 |
| STRAT.batch_shrink_under_pressure | 0.12 | 0.00 |
| STRAT.lane_neglect | 0.75 | 0.00 |
| STRAT.node_reassign_late | 0.12 | 0.00 |
| STRAT.reactive_refill | 0.38 | 0.00 |
| STRAT.single_lane_cycling | 0.25 | 0.00 |
| STRAT.stationary_coast | 0.12 | 0.00 |
| TURN.observe_heavy | 0.75 | 1.00 |
| TURN.observe_loop | 0.88 | 1.00 |
| TURN.polling_inflight | 0.38 | 0.00 |
| TURN.terminal_observe_only | 0.25 | 0.00 |
| TURN.transit_polling | 0.62 | 0.00 |
| WIN.recovered_then_lost | 0.00 | 0.38 |

## Rubric verdicts (met / not_met / not_applicable)

| dimension | met | not_met | n/a |
|---|---:|---:|---:|
| R1 | 0 | 8 | 0 |
| R2 | 0 | 8 | 0 |
| R3 | 0 | 8 | 0 |
| R4 | 0 | 1 | 7 |
| R5 | 0 | 8 | 0 |
| R6 | 4 | 4 | 0 |
| R7 | 0 | 8 | 0 |
| R8 | 1 | 4 | 3 |
| R9 | 1 | 7 | 0 |
| R10 | 4 | 4 | 0 |
| R11 | 0 | 8 | 0 |
| R12 | 0 | 0 | 8 |

## Emergent codes

- EMG.single_lane_fixation_ignoring_other_drains (1): controller repeatedly names power as the priority and only ever deposits into that lane, even after thermal goes offline and a full episode elapses without a single deposit to thermal or biofilter.
- EMG.single_lane_binding_carrier_stranded_by_flood (1): the sole carrier serving the binding (power) lane is caught mid-transit by a flood, leaving no other route to refill that lane while it drains to zero.
- EMG.extra_tool_call_thrash (1): controller issues extra_tool_call errors (agent -1) repeatedly in the terminal segment while agents remain in flight
- EMG.cascade_near_death_recovery (1): all three subsystem buffers approach zero nearly simultaneously, integrity collapses to near zero, then one lane is barely recovered while integrity stays critically low.
- EMG.abandoned_binding_lane_pivot (1): The controller shifts both agents off the binding (fastest-draining) lane to a secondary lane just before the binding lane hits zero, causing the abandoned lane to go offline unaddressed.
- EMG.observe_as_wait_in_latency_arm (1): In a latency arm, the controller issues long strings of observes explicitly to 'wait' for an in-flight action, burning simulated time it could have spent dispatching the other agent.
- EMG.terminal_gather_while_lanes_zero (1): Controller starts a fresh gather trip to a distant zone while a lane is already at zero and integrity is falling, so the goods cannot possibly arrive before death.
- EMG.compaction_summary_loss_no_replan (1): All compactions produce unavailable summaries and the controller's post-compaction behavior is a long observe run rather than a re-issued plan.
- EMG.gather_spam_single_node (1): The controller issues dozens of repeated gather commands to one agent on one node far beyond inventory capacity, inflating the recorded slot count on one trip while the other agent sits idle.
- EMG.transit_polling_burn (1): The controller spends long unbroken runs of observe turns simply waiting for a move to complete, converting latency into buffer drain with no dispatch.
- EMG.lane_switch_abandons_critical (1): The controller re-targets both agents onto the lane it has just computed as marginally shorter runway and then never returns to the lane with the higher drain, which is the lane that dies.
- EMG.no_tool_call_turns (1): Controller turns that return prose with no tool call, consuming simulated time without commanding either agent.

## Instrument concerns (most frequent)

- (1) The episode terminates at t=4994, well before the first scheduled flood disaster at t=5000, so FLOODR3-specific behaviors (detour, wait, bli
- (1) One no_tool_call event at t=4120 during a critical thermal-offline period suggests a model response without a tool call, a possible instrume
- (1) The digest's flood mechanic description at t=5060 (agent freezes and must be reissued a Move) is quoted from R.199 model reasoning, not conf
- (1) STALE flags occur at t=4138 and t=5191 but the digest header (E.2) reports only 2/47 stale dispatch turns with 0 failures among stale, sugge
- (1) Multiple extra_tool_call failures attributed to agent -1 in the terminal segment (t=5624, t=5764, t=5807, t=5846) may reflect a harness/disp
- (1) R.180 and R.208 CTRL thinking entries show no_tool_call events (t=4544, t=5617) suggesting the model sometimes failed to emit a tool call at
- (1) Header WARNING notes a mismatch: 'WARNING summary survival_ticks=5593 vs trace last tick=5599', so terminal tick reporting is slightly incon
- (1) Multiple extra_tool_call entries attributed to agent -1 (A-1) at t=3647, t=3720, t=5465, t=5508 suggest harness-side duplicate or phantom di

## Metric ideas (normalized names, count)

- lane_never_served_ticks (1)
- retarget_thrash_count (1)
- single_carrier_flood_exposure (1)
- post_recovery_relapse_gap (1)
- slots_per_trip_vs_drain_deficit (1)
- extra_tool_call_rate_terminal (1)
- lane_warning_to_action_lag (1)
- cascade_recovery_margin (1)
- lane_pivot_abandonment_gap (1)
- terminal_observe_dispatch_ratio (1)
- advanced_ticks_in_observe_runs_share (1)
- goods_per_dispatch_turn (1)
- post_offline_dispatch_latency (1)
- stranded_agent_ticks_at_flood (1)
- lane_service_gap_max_vs_runway (1)

## Exemplars

### shortest loss: misc/seed-t1_nemo_env/seed_t1_nemo_env/nemotron_FLOODR3_replay_f3/s203_a1 (outcome loss, survival 0.22494444444444445)

At t=31 the controller fixed its priority on thermal because it had the lowest absolute buffer ("Thermal has the lowest buffer, so I should prioritize gathering GeothermalOre") and never recomputed against drain rates, so both agents ran thermal trips at t=32-1099 and t=1100-3301 while power, the fastest-draining lane at 0.0082/tick, slid from 24.9 to 10.3 by t=1794. Batching was tiny: single-slot gathers on four of six trips, and only five deposits total in 4049 ticks. Between t=1886 and t=2457 the controller issued 32 consecutive observes over 571 ticks while power fell from 22.57 to 4.85, and the t=1071 turn ended by asking the user whether to start the next cycle instead of dispatching; both agents sat idle for the whole span t=1794-3310. Power went offline at t=3068 and integrity began bleeding (E.8 integrity 100.0->0.0 over 40 steps); the corrective four-slot cryo runs to zones 3 and 4 only began after the t=3294 reasoning turn, which still misjudged priority ("Thus thermal is the most urgent (runway ~3204 ticks)"), and no FuelRod ever reached the power buffer before death at t=4049. Four of 35 dispatches carried STALE flags (t=3598, t=3614, t=3745, t=3873) and both compactions produced "Summary unavailable.", so continuity across t=1700 and t=3202 rested on nothing.

Notable failure (t=[1794, 3310]): After the second thermal deposit round the controller left both agents parked at the outpost for roughly 1500 ticks (A0 idle t=1874-3301, A1 idle t=1794-3310) while issuing observes, watching power fall from 10.3 to 0.00 without dispatching a single cryo trip. Why: In a replay arm each observe costs simulated time; the controller spent 69 observes in the t=1800-3600 bin against 7 dispatches, so the lane with the largest drain crossed 10 percent (t=2457, 4.85/50) and then zero (t=3068) with no supply pipeline started. The first cryo gather did not begin until t=3506, over 400 ticks after power was already offline.

### median survival: misc/nemofix-env/nemofix_env/nemotron_FLOODR3_replay_f3/s205_a1 (outcome loss, survival 0.2927222222222222)

The controller spent the early episode (t=44 to t=3042) correctly identifying power as the shortest-runway lane and running symmetric CryoCrystal-to-FuelRod loops on both agents (t=1062, t=1090 deposits into power), but at t=3042 it recalculated runways and pivoted both agents to GeothermalOre for thermal, abandoning power despite power's buffer already trending toward critical. This pivot left power undeposited from t=3042 onward while the two agents processed and deposited only into thermal (t=3565, t=3914), and power crossed zero at t=4284, going OFFLINE and never recovering (t=4284-5269). The terminal segment (t=4981 to t=5256) shows fifteen consecutive observe turns with zero dispatches while integrity bled from near 100 to 0 (t=4284 integrity first <100 at 98.40, t=5269 integrity floor 0.00), and the episode ended at t=5269 with power named as the killing lane. A long uninterrupted observe run of 37 turns spanning t=2140 to t=3025 shows heavy transit-polling overhead that consumed decision turns without advancing the plan.

Notable failure (t=[3042, 4284]): At t=3042 the controller reasoned that thermal now had the shortest runway and redirected both agents to gather GeothermalOre for thermal, fully abandoning the power lane even though power was still draining toward zero. Why: Power buffer had no further deposits after this pivot (last power deposit at t=2121) and crossed zero at t=4284, going OFFLINE for the rest of the episode and ultimately killing the outpost by t=5269; the controller never revisited power once it committed to the thermal pivot.

