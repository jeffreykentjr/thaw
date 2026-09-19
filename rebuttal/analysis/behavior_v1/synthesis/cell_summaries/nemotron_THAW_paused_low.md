# Cell nemotron|THAW|paused|low

Units read: 13 (keeper-cell 10); wins 0/13; mean survival 0.375

## Codes (reader; mechanical in parentheses; fraction of units)

| code | reader | mechanical |
|---|---:|---:|
| ADAPT.drain_ramp_noticed | 0.15 | 0.00 |
| ADAPT.no_reassign | 0.46 | 0.00 |
| ADAPT.unlock_used | 0.08 | 0.00 |
| COORD.convergence | 0.08 | 0.00 |
| COORD.idle_agent | 0.31 | 0.62 |
| COORD.role_split_lane | 0.62 | 0.31 |
| COORD.symmetric | 0.38 | 0.23 |
| DEATH.integrity_bleed_slow | 0.77 | 0.00 |
| DEATH.late_error | 0.85 | 0.00 |
| DEATH.multi_lane_collapse | 0.23 | 0.15 |
| DEATH.single_lane_starvation | 0.77 | 0.85 |
| EMG.biofilter_never_served | 0.08 | 0.00 |
| ERR.energy_stall | 1.00 | 1.00 |
| ERR.exhaustion_retry_loop | 0.08 | 0.00 |
| ERR.failed_precondition_any3 | 0.00 | 0.62 |
| ERR.failed_precondition_loop | 0.62 | 0.00 |
| ERR.interrupt_inflight | 0.38 | 0.31 |
| ERR.route_commit_mistake | 0.31 | 0.00 |
| ERR.self_interrupt_chain | 0.08 | 0.00 |
| ERR.slot_misread | 0.31 | 0.00 |
| ERR.stale_dispatch | 0.46 | 0.08 |
| ERR.stale_dispatch_failed | 0.15 | 0.00 |
| LAT.death_spiral | 0.38 | 0.00 |
| LAT.idle_while_deliberating | 0.15 | 0.00 |
| LAT.recovered_then_relapsed_lane | 0.08 | 0.00 |
| META.mechanics_misbelief | 0.85 | 0.00 |
| META.mistake_admitted | 0.15 | 0.00 |
| META.plan_explicit | 0.92 | 0.00 |
| META.priority_named_not_acted | 0.23 | 0.00 |
| META.summary_unavailable | 0.62 | 0.62 |
| STRAT.bank_to_max | 0.08 | 0.00 |
| STRAT.batch1 | 0.69 | 0.92 |
| STRAT.batch4 | 0.23 | 0.08 |
| STRAT.batch_shrink_under_pressure | 0.15 | 0.00 |
| STRAT.lane_neglect | 0.85 | 0.00 |
| STRAT.lane_never_served | 0.08 | 0.00 |
| STRAT.node_overharvest_depletion | 0.08 | 0.00 |
| STRAT.reactive_refill | 0.46 | 0.00 |
| STRAT.single_lane_cycling | 0.31 | 0.00 |
| STRAT.stationary_coast | 0.08 | 0.00 |
| TURN.act_heavy | 0.15 | 0.62 |
| TURN.clock_use_advance | 0.38 | 1.00 |
| TURN.clock_use_wait_for | 0.54 | 0.92 |
| TURN.observe_heavy | 0.08 | 0.00 |
| WIN.recovered_then_lost | 0.00 | 0.62 |

## Rubric verdicts (met / not_met / not_applicable)

| dimension | met | not_met | n/a |
|---|---:|---:|---:|
| R1 | 0 | 13 | 0 |
| R2 | 2 | 11 | 0 |
| R3 | 0 | 13 | 0 |
| R4 | 2 | 1 | 10 |
| R5 | 0 | 13 | 0 |
| R6 | 6 | 7 | 0 |
| R7 | 0 | 3 | 10 |
| R8 | 0 | 12 | 1 |
| R9 | 1 | 12 | 0 |
| R10 | 4 | 9 | 0 |
| R11 | 0 | 13 | 0 |
| R12 | 0 | 0 | 13 |

## Emergent codes

- EMG.biofilter_never_served (2): One lane receives zero deposits across the entire episode while the other two are cycled.
- EMG.inert_gather_storm (1): A run of many consecutive gather calls returning ok/INERT with zero ticks elapsed, indicating the model repeatedly issues the same rejected action without adapting.
- EMG.energy_death_march_loop (1): The controller repeatedly sends both agents on a full round trip that exhausts energy mid-route, forcing a return to regenerate, without shortening the trip or resting first, repeating the failed pattern several times before death.
- EMG.instrument_extra_tool_call_noise (1): Repeated harness-level entries labeled as agent -1 extra_tool_call valid=false appearing alongside legitimate dispatches, cluttering the event log without an in-fiction agent.
- EMG.energy_confusion_spiral (1): the controller repeatedly narrates confusion about a stuck low-energy state and tries redundant wait_for calls instead of recognizing an energy-stall mechanic.
- EMG.biofilter_dead_lane (1): a lane deposited into so rarely (2 units total across the episode) that it is functionally never served despite named as critical
- EMG.energy_regen_debug_loop (1): controller repeatedly retries process/advance_ticks while an agent slowly regenerates energy, narrating each small increment instead of a single longer wait.
- EMG.power_lane_starved_by_thermal_priority (1): Controller's stated lane priority (thermal) consumes the sole processing agent while the assigned power-lane agent goes idle and cannot process/deposit, causing power to run dry.
- EMG.single_agent_energy_death_spiral (1): One agent alternates between zero-energy transit and outpost recharge in a widening loop, burning ticks and dragging the outpost toward death while the second agent remains passive.
- EMG.rest_starved_processing_loop (1): An exhausted agent is repeatedly commanded to process/move despite zero energy, producing a run of exhausted results while resources sit unused in inventory.
- EMG.throughput_below_drain (1): The controller's steady loop deposits fewer units per lane per unit time than the lane drains, so buffers fall monotonically from t=0 without any error event.
- EMG.aborted_cycle_streak (1): One agent runs three consecutive full round trips that complete no gather, producing zero deposits for its lane for the rest of the episode.

## Instrument concerns (most frequent)

- (1) All four compaction summaries are 'Summary unavailable', removing the ability to verify META.plan_explicit persistence across compactions fr
- (1) The inert-gather storm at t=3677 shows 17 near-duplicate E-log entries collapsed to zero simulated ticks each, which may reflect a harness q
- (1) STALE(arrival_bet) flags at t=388 and t=832 indicate the controller's dispatch basis was already outdated at issue time, a clock/harness int
- (1) WARNING summary survival_ticks=4733 vs trace last tick=4742 indicates a small discrepancy between summary and trace horizon.
- (1) Repeated A-1 extra_tool_call valid=false lines throughout the event log appear to be harness-side noise duplicating legitimate CTRL dispatch
- (1) R.69 shows garbled/corrupted text output at t=1401 ('……." ……." ...') suggesting a possible generation or rendering truncation artifact.
- (1) E.11 and E.12 show malformed/garbled tool call text (e.g. 'A-1 wait_for(agent_id 1 earlier? Actually we sent agent 1 to move to zone 1?...')
- (1) E.7, E.10, E.21, E.23, E.33 record no_tool_call events which may reflect a harness/tool-surface hiccup rather than a deliberate model choice

## Metric ideas (normalized names, count)

- exhaustion_stall_ticks (2)
- inert_gather_rate (2)
- energy_stall_duration (1)
- inert_action_run_length (1)
- energy_gated_trip_abort_count (1)
- offline_to_death_integrity_slope (1)
- energy_stall_turns (1)
- lane_never_served_flag (1)
- lane_deposit_share (1)
- named_critical_to_dispatch_lag (1)
- self_interrupt_rate (1)
- single_agent_lane_abandonment_ticks (1)
- energy_exhaustion_recovery_latency (1)
- exhausted_action_run_length (1)
- cross_lane_misprioritization_lag (1)

## Exemplars

### shortest loss: misc/nemofix-env/nemofix_env/nemotron_THAW_paused/s201_a1 (outcome loss, survival 0.2629444444444444)

The episode began with a disciplined single-slot thermal loop at t=2-1191 that raised thermal from 20 to 26, followed by a first power delivery at t=1192-1626 that lifted power from 11.6 to 14.6. From t=1808 onward the controller repeatedly discovered both agents stranded mid-route at zero energy and reversed them to the outpost to regenerate, a pattern that recurred at t=2629, t=3312, and t=4106, each iteration consuming a full ~500-700 tick round trip without any deposit. Power crossed below 10% at t=3312 and went fully offline at t=3864, after which integrity collapsed continuously from 86.8 at t=3864 to 0.0 at t=4733 with no successful power deposit ever landing again. The terminal segment (t=3894-4733) shows the controller still dispatching agents toward Zone 3 for CryoCrystal even as integrity fell from 7.30 to 0.00, ending in death at t=4733 with power as the sole killing lane while thermal (7.83) and biofilter (8.88) remained comparatively higher.

Notable failure (t=[1808, 4733]): The controller repeatedly sent both agents on long round trips to Zone 3 that exceeded their energy budget, causing them to strand mid-route, reverse to regenerate, and repeat the cycle at least three more times (t=1808, t=2629, t=3312, t=4106) while power buffer drained to zero and stayed offline until death. Why: The controller never shortened the trip, staged an energy reserve before departure, or diversified the lane strategy; each failed attempt cost hundreds of ticks of pure idle/transit time that the power lane's runway (~1645 ticks at t=1400 per the summary) could not absorb, and integrity then bled from 100 to 0 over roughly 869 ticks after the offline transition at t=3864.

### median survival: misc/seed-w1_nemo_env/seed_w1_nemo_env/nemotron_THAW_paused/s0_a1 (outcome loss, survival 0.3517777777777778)

The controller opened with a clear lane-priority plan at t=1, sending both agents to gather CryoCrystal for power, and early cycles like A0.C1 at t=2-827 successfully deposited into power. A route/state mistake at t=2950-2951 wasted a process attempt at Zone 1 instead of the outpost, forcing a costly correction. From t=4423 onward, thermal gathers repeatedly returned INERT (t=4423, t=5548), suggesting the thermal node had become effectively unavailable while the controller kept dispatching the same gather. Both thermal and power buffers hit zero simultaneously at t=6102, triggering integrity collapse; power was briefly restored at t=6222 but thermal never recovered before death at t=6332. The terminal segment shows the controller correctly triaging power over thermal at t=6221 reasoning explicitly about drain-rate arithmetic, but too late to save the thermal lane.

Notable failure (t=[6102, 6332]): Both thermal and power subsystems went offline simultaneously at t=6102, and thermal never recovered before integrity hit zero at t=6332, despite power briefly returning online at t=6222. Why: Both agents were stuck in long moves to Z0 (idle 657t and 750t spans in the preceding cycles A0.C8 and A1.C7), and repeated INERT gathers at t=4423 and t=5548 show the thermal-supplying lane was neglected while both agents focused on power/CryoCrystal runs, leaving thermal's buffer to drain to zero unattended.

