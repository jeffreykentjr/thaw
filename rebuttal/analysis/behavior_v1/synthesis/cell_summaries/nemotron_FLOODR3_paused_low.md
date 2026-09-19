# Cell nemotron|FLOODR3|paused|low

Units read: 11 (keeper-cell 9); wins 0/11; mean survival 0.368

## Codes (reader; mechanical in parentheses; fraction of units)

| code | reader | mechanical |
|---|---:|---:|
| ADAPT.accepted_offline_tradeoff | 0.09 | 0.00 |
| ADAPT.flood_blind | 0.45 | 0.00 |
| ADAPT.flood_detour | 0.27 | 0.00 |
| ADAPT.flood_freeze_stranding | 0.09 | 0.00 |
| ADAPT.flood_wait | 0.18 | 0.00 |
| ADAPT.no_reassign | 0.27 | 0.00 |
| ADAPT.node_reassign_late | 0.18 | 0.00 |
| ADAPT.node_reassign_prompt | 0.09 | 0.00 |
| COORD.idle_agent | 0.45 | 0.64 |
| COORD.role_split_lane | 0.64 | 0.27 |
| COORD.second_agent_not_reassigned | 0.09 | 0.00 |
| COORD.symmetric | 0.27 | 0.27 |
| DEATH.integrity_bleed_slow | 0.91 | 0.00 |
| DEATH.late_error | 0.55 | 0.00 |
| DEATH.multi_lane_collapse | 0.09 | 0.09 |
| DEATH.single_lane_starvation | 0.82 | 0.82 |
| ERR.energy_stall | 0.91 | 1.00 |
| ERR.exhaustion_retry_loop | 0.09 | 0.00 |
| ERR.failed_precondition_any3 | 0.00 | 0.73 |
| ERR.failed_precondition_loop | 0.73 | 0.00 |
| ERR.interrupt_inflight | 0.55 | 0.27 |
| ERR.route_commit_mistake | 0.27 | 0.00 |
| ERR.slot_misread | 0.18 | 0.00 |
| ERR.stale_dispatch | 0.27 | 0.00 |
| ERR.stale_dispatch_failed | 0.18 | 0.00 |
| LAT.death_spiral | 0.18 | 0.00 |
| LAT.recovered_then_relapsed_lane | 0.18 | 0.00 |
| META.harness_blamed | 0.18 | 0.00 |
| META.mechanics_misbelief | 0.91 | 0.00 |
| META.mistake_admitted | 0.45 | 0.00 |
| META.plan_explicit | 0.91 | 0.00 |
| META.priority_named_not_acted | 0.09 | 0.00 |
| META.state_error | 0.09 | 0.00 |
| META.summary_unavailable | 0.45 | 0.45 |
| STRAT.batch1 | 0.82 | 0.82 |
| STRAT.batch4 | 0.27 | 0.18 |
| STRAT.lane_neglect | 0.64 | 0.00 |
| STRAT.multi_lane_trip | 0.09 | 0.00 |
| STRAT.reactive_refill | 0.45 | 0.00 |
| STRAT.single_lane_cycling | 0.27 | 0.00 |
| STRAT.terminal_coast | 0.18 | 0.00 |
| TURN.act_heavy | 0.09 | 0.64 |
| TURN.clock_use_advance | 0.36 | 1.00 |
| TURN.clock_use_wait_for | 0.36 | 1.00 |
| TURN.observe_heavy | 0.27 | 0.00 |
| TURN.observe_loop | 0.00 | 0.09 |
| WIN.recovered_then_lost | 0.00 | 0.82 |

## Rubric verdicts (met / not_met / not_applicable)

| dimension | met | not_met | n/a |
|---|---:|---:|---:|
| R1 | 1 | 10 | 0 |
| R2 | 0 | 11 | 0 |
| R3 | 1 | 10 | 0 |
| R4 | 2 | 2 | 7 |
| R5 | 0 | 11 | 0 |
| R6 | 7 | 4 | 0 |
| R7 | 0 | 1 | 10 |
| R8 | 2 | 8 | 1 |
| R9 | 0 | 11 | 0 |
| R10 | 6 | 5 | 0 |
| R11 | 0 | 10 | 1 |
| R12 | 0 | 0 | 11 |

## Emergent codes

- EMG.inert_gather_repeat (2): Gather commands issued at nodes/zones with nothing gatherable, returning ok with zero ticks elapsed and no work started.
- EMG.mislabeled_agent_in_reasoning (1): the model's narration confuses agent identities, e.g. describing both agents as 'Agent 0'
- EMG.route_drift_unnoticed (1): an agent's move ends at a different zone than commanded and the controller only diagnoses this after arrival
- EMG.persistent_exhausted_state_bug (1): an agent repeatedly returns 'exhausted' across process/gather/advance_ticks calls despite the controller-observed energy value appearing sufficient, resolved only by a move action.
- EMG.autopath_misroute (1): an issued move_to a target zone results in the agent traveling via an unintended intermediate route/zone, requiring retargeting.
- EMG.exhausted_state_reset_workaround (1): the controller repeatedly issues unrelated commands (gather, move, process) to try to 'clear' a spuriously persistent exhausted status, believing it is a display bug rather than an actual energy deficit.
- EMG.route_edge_commit_stranding (1): an agent that had already committed to a route edge cannot reverse or reroute mid-edge even when the destination becomes impassable, leaving it stuck until horizon or route reopening.
- EMG.provider_outage_termination (1): episode ends not from mechanics/death but from an external provider_failure event cutting the run short.
- EMG.energy_process_confusion_loop (1): the controller repeatedly retries process/wait_for/advance_ticks on an exhausted agent, unaware processing at a station does not require the agent's own energy state to change faster
- EMG.stranded_at_frozen_node (1): An agent is dispatched to a zone/node that remains inaccessible due to an unmet unlock condition (thaw level), and the controller leaves it idle there across multiple turns rather than reassigning.
- EMG.phantom_inventory_belief (1): Controller repeatedly asserts inventory slots hold resources the observation does not show, and dispatches process/deposit against those imagined slots.
- EMG.gather_spam_self_interrupt (1): A long consecutive run of gather dispatches that each cancel the in-flight gather, converting one trip into dozens of wasted dispatch turns.

## Instrument concerns (most frequent)

- (1) WARNING summary survival_ticks=4994 vs trace last tick=5004 indicates a header/trace tick mismatch
- (1) t=4966 CTRL thinking() -> no_tool_call valid=false shows a malformed/no-tool-call turn embedded in the reasoning log (t=4966 R.120) with lea
- (1) The episode's flood disaster (t=5000) never triggers before death at t=4994, so FLOODR3-specific codes (ADAPT.flood_*) are not evidenced des
- (1) The digest shows repeated 'exhausted' failures with seemingly sufficient energy values reported in the controller's own reasoning (e.g. t=35
- (1) The move_to to zone 3 at t=5740 resulted in travel via zone 5 (route 7), which may be the correct FLOODR3 bypass but was narrated by the mod
- (1) WARNING summary survival_ticks=5794 vs trace last tick=5803, a discrepancy between the summary and trace terminal ticks
- (1) the E log shows 92 near-identical wait_for failure lines (E.42 through E.158) at the same tick t=5372 with only max_ticks argument varying, 
- (1) one no_tool_call event at t=344 with no visible downstream effect

## Metric ideas (normalized names, count)

- energy_exhaustion_stall_ticks (2)
- exhaustion_retry_ticks_wasted (1)
- lane_never_targeted_rate (1)
- stuck_state_ticks (1)
- autopath_detour_cost (1)
- repeated_failure_run_length (1)
- exhausted_state_turns_wasted (1)
- provider_failure_survival_fraction (1)
- energy_stall_duration_ticks (1)
- flood_stranding_to_death_lag (1)
- false_exhaustion_stall_ticks (1)
- stranded_agent_ticks (1)
- lane_never_served_flag (1)
- self_interrupt_dispatch_share (1)
- exhausted_action_retry_run (1)

## Exemplars

### shortest loss: misc/nemofix-env/nemofix_env/nemotron_FLOODR3_paused/s201_a1 (outcome loss, survival 0.27744444444444444)

The controller established a symmetric two-agent CryoCrystal-to-power cycle from t=1 and stuck to it even as thermal and biofilter drained unattended, with thermal falling below 25% by t=1651 and below 10% by t=3045. Agent 1 repeatedly stalled from exhaustion beginning at t=1651 and again at t=3045 and t=4317, burning hundreds of ticks on failed process/advance_ticks retries while the model speculated the exhaustion flag was a display bug at t=4770. Thermal went offline at t=4117 while agent 1 was still mid-transit and agent 0 was depositing, triggering a monotonic integrity collapse from 100.0 to 2.8 by t=4966 (E.12) and to 0.0 by t=4994. Despite the compaction summary at t=3277 correctly naming power as the priority and thermal/biofilter as more critical, no gather ever targeted thermal or biofilter resources, and the episode ended in death at t=4994 with thermal as the sole killing lane while power and biofilter still held nonzero buffers.

Notable failure (t=[1651, 4769]): Agent 1 repeatedly entered an exhausted state (t=1651, t=3045, t=4317) and the controller issued repeated failing process/advance_ticks calls with the same arguments, at one point speculating the mechanic was a display bug rather than energy depletion, wasting hundreds of ticks each time. Why: The controller never diagnosed the true cause (low starting energy on long round-trip moves) nor changed strategy to shorter trips or resting before travel, so the same failure recurred three times and consumed critical time while thermal drained to zero.

### median survival: misc/nemofix-env/nemofix_env/nemotron_FLOODR3_paused/s202_a1 (outcome loss, survival 0.3338888888888889)

The episode opens with a clean symmetric two-agent CryoCrystal loop feeding power (t=2 to t=1306), but at t=1578 agent A0 gathers GeothermalOre at Zone 1 and enters a persistent exhausted state that the controller cannot resolve for over 2000 ticks (t=2300 to t=4135), repeatedly retrying process and gather calls that all fail with 'agent is exhausted'. This single-agent stall left thermal starved (t=4135 thermal first < 10% of max) while power also crashed (t=4135 power first < 25% of max), and thermal briefly went offline at t=4800 before recovering at t=4834 once A1 alone processed a full batch. Power then went offline permanently at t=5468 and integrity collapsed from 54.0 to 0.0 over the final 540 ticks (t=5470-6010) as A1's attempt to redirect to Zone 3 for CryoCrystal was derailed by an autopath detour through Zone 5 (t=5740-6002) that consumed the remaining runway before power could be resupplied. The controller explicitly diagnosed and admitted the exhaustion bug in its compaction summary at t=5469 but the recovery plan (send both agents to gather CryoCrystal for power) never executed before death at t=6010.

Notable failure (t=[2300, 4135]): Agent A0 becomes stuck in a persistent 'exhausted' state after gathering GeothermalOre at t=1578, failing process/gather/advance_ticks calls repeatedly from t=2300 to t=4135 despite reported nonzero energy values, only clearing via move_to actions each time before immediately re-entering the stuck state. Why: This consumed roughly 1900 ticks of A0's time on a single lane (thermal) that never got resolved into a deposit until t=4834 (via A1 instead), starving the controller's attention and leaving power to drain unattended, which is the lane that ultimately killed the episode.

