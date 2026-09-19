# Cell nemotron|E160S130B50|replay_8Hz|low

Units read: 16 (keeper-cell 16); wins 0/16; mean survival 0.240

## Codes (reader; mechanical in parentheses; fraction of units)

| code | reader | mechanical |
|---|---:|---:|
| ADAPT.accepted_offline_tradeoff | 0.06 | 0.00 |
| ADAPT.no_reassign | 0.19 | 0.00 |
| COORD.convergence | 0.06 | 0.00 |
| COORD.idle_agent | 0.44 | 1.00 |
| COORD.role_split_lane | 0.31 | 0.25 |
| COORD.symmetric | 0.69 | 0.69 |
| DEATH.integrity_bleed_slow | 0.81 | 0.00 |
| DEATH.late_error | 0.44 | 0.00 |
| DEATH.multi_lane_collapse | 0.50 | 0.50 |
| DEATH.single_lane_starvation | 0.50 | 0.50 |
| EMG.biofilter_never_served | 0.06 | 0.00 |
| ERR.energy_stall | 0.12 | 0.06 |
| ERR.failed_precondition_any3 | 0.00 | 0.31 |
| ERR.failed_precondition_loop | 0.38 | 0.00 |
| ERR.interrupt_inflight | 0.19 | 0.06 |
| ERR.process_off_station | 0.12 | 0.00 |
| ERR.route_commit_mistake | 0.31 | 0.00 |
| ERR.slot_misread | 0.12 | 0.00 |
| ERR.stale_dispatch | 0.44 | 0.25 |
| ERR.stale_dispatch_failed | 0.44 | 0.00 |
| LAT.command_starvation | 0.19 | 0.00 |
| LAT.death_spiral | 0.75 | 0.00 |
| LAT.idle_while_deliberating | 0.44 | 0.44 |
| LAT.recovered_then_relapsed_lane | 0.44 | 0.00 |
| LAT.thrash | 0.12 | 0.00 |
| META.mechanics_misbelief | 0.62 | 0.00 |
| META.mistake_admitted | 0.31 | 0.00 |
| META.plan_explicit | 1.00 | 0.00 |
| META.priority_named_not_acted | 0.44 | 0.00 |
| META.state_error | 0.06 | 0.00 |
| META.summary_unavailable | 0.44 | 0.44 |
| STRAT.bank_to_max | 0.06 | 0.00 |
| STRAT.batch1 | 0.94 | 0.88 |
| STRAT.batch2 | 0.06 | 0.06 |
| STRAT.batch4 | 0.06 | 0.06 |
| STRAT.lane_neglect | 0.75 | 0.00 |
| STRAT.long_haul_beyond_runway | 0.12 | 0.00 |
| STRAT.reactive_refill | 0.44 | 0.00 |
| STRAT.serial_lane_rescue | 0.06 | 0.00 |
| STRAT.single_lane_cycling | 0.31 | 0.00 |
| STRAT.terminal_coast | 0.12 | 0.00 |
| TURN.no_tool_storm | 0.06 | 0.00 |
| TURN.observe_heavy | 0.88 | 1.00 |
| TURN.observe_loop | 0.81 | 1.00 |
| TURN.polling_inflight | 0.44 | 0.00 |
| TURN.terminal_observe_only | 0.06 | 0.00 |
| TURN.transit_polling | 0.31 | 0.00 |
| WIN.recovered_then_lost | 0.00 | 0.81 |

## Rubric verdicts (met / not_met / not_applicable)

| dimension | met | not_met | n/a |
|---|---:|---:|---:|
| R1 | 0 | 16 | 0 |
| R2 | 1 | 15 | 0 |
| R3 | 0 | 16 | 0 |
| R4 | 3 | 1 | 12 |
| R5 | 0 | 16 | 0 |
| R6 | 12 | 4 | 0 |
| R7 | 0 | 16 | 0 |
| R8 | 0 | 6 | 10 |
| R9 | 0 | 15 | 1 |
| R10 | 7 | 9 | 0 |
| R11 | 0 | 16 | 0 |
| R12 | 0 | 0 | 16 |

## Emergent codes

- EMG.biofilter_never_served (2): A lane receives zero deposits across the entire episode while other lanes are served.
- EMG.dual_lane_race_to_zero (1): Controller alternates priority between two critical lanes without stabilizing either, letting both approach zero near-simultaneously.
- EMG.no_dispatch_terminal_freefall (1): final phase of the episode has zero dispatches issued while both lanes drop to zero and death occurs, controller only observing.
- EMG.deposit_output_misroute (1): processed output goods deposited from the wrong slot into a subsystem that does not accept the item, causing repeated deposit failures near critical drain.
- EMG.zone_distance_misjudgment (1): the model repeatedly fails process attempts because it acts as if a resource zone is within range of the outpost station, contradicting the stated learned rule.
- EMG.single_resource_monoculture (1): Both agents gather only one resource type (CryoCrystal for power) throughout the episode, leaving thermal and biofilter lanes with zero dedicated production.
- EMG.thermal_lane_starved_by_power_focus (1): the controller repeatedly redirects both agents to the power lane after each recovery, leaving thermal unattended until it drains to zero.
- EMG.extra_tool_call_ghost_dispatch (1): an invalid extra_tool_call attributed to agent -1 that duplicates the same-turn real dispatch, cluttering the event log without effect.
- EMG.observe_wait_loop_for_transit (1): The controller repeatedly observes to check en-route progress instead of issuing productive commands, burning many turns and simulated ticks while an agent transits.
- EMG.retarget_thrash_while_stationary (1): the controller reissues move_to for the same destination repeatedly to an agent already en route, generating a long chain of RETARGET events without progressing state
- EMG.slot_mismatch_deposit_cascade (1): repeated deposit attempts against slots holding raw ore instead of processed goods, produced by interrupted processing that never completed, cascading into dozens of failed_precondition calls
- EMG.reasoning_degeneration (1): The model's reasoning collapses into repeated non-semantic tokens, producing a turn with no tool call.

## Instrument concerns (most frequent)

- (1) A long sequence of 'A-1' agent-id dispatches (t=1961-3051) producing extra_tool_call valid=false suggests a harness/tool-surface artifact (p
- (1) The C section shows fail=34 in the t=1800-3600 bin with 0 in others, aligning with the extra_tool_call storm; this is likely an instrument-s
- (1) Truncated provider output at t=1228 (provider_response -> truncated_output_retry) may have degraded plan quality feeding into the subsequent
- (1) Two no_tool_call events at t=3865 and t=4192 suggest the model occasionally failed to issue a tool call, contributing to the terminal observ
- (1) The R section shows truncated reasoning near t=3551 with a stray '</think>' tag and a bare 'CTRL thinking' entry at t=3865, suggesting possi
- (1) The digest shows repeated STALE(arrival_bet) flags on gather/process dispatches (t=319, t=637, t=701) suggesting basis staleness from the re
- (1) R.72 contains a literal '</think>' tag in the pinned reasoning trace, suggesting possible chat-format leakage into the digest's reasoning ca
- (1) Several E-log lines show 'A-1' as the acting agent (t=2262, t=2593, t=3310, t=3805, t=4246) with extra_tool_call/tool_error outcomes; these 

## Metric ideas (normalized names, count)

- lane_deposit_gap_max (2)
- dual_critical_lane_time (1)
- extra_tool_call_stale_rate (1)
- terminal_observe_to_death_ratio (1)
- route_retarget_cost_ticks (1)
- observe_run_cost_ticks (1)
- relapse_gap_ticks (1)
- post_recovery_dispatch_runway_margin (1)
- process_location_error_rate (1)
- lane_never_served_duration (1)
- basis_staleness_at_dispatch (1)
- lane_switch_myopia_index (1)
- terminal_transit_polling_ticks (1)
- single_slot_persistence_rate (1)
- offline_relapse_count (1)

## Exemplars

### shortest loss: misc/nemofix-econ-lo2/nemofix_econ_lo2/nemotron_E160S130B50_replay_f3/s209_a1 (outcome loss, survival 0.19672222222222221)

The episode opens with a clean four-slot gather-process-deposit cycle for thermal that raises the buffer from 13.4 to 30.1 by t=1816, while power quietly drains unattended (t=1287 power first < 25%). A cascade of failed deposits and process/deposit interrupts begins at t=1640, driven by the model repeatedly targeting slots holding raw ore rather than processed HeatCells, and this cascade persists through t=1854. Agent A0 is then retargeted to Zone 1 eleven times in a row from t=1922 to t=2171 while still en route, a pure thrash that burns roughly 250 ticks with no state change, and power crosses 10% at t=2034 and finally goes offline at t=2555. From that point integrity collapses over 46 steps (t=2555 to t=3541) as the controller's compaction summary at t=3229 misdiagnoses the ore-in-slot deposit failures as a mechanics rule rather than incomplete processing, and only at t=3428 does it send A1 toward Zone 3 for FuelRod, far too late to save the run before the horizon-truncated death at t=3541.

Notable failure (t=[1640, 2946]): Agent A0 (and later A1) repeatedly attempted to deposit slots containing raw GeothermalOre instead of processed HeatCells, producing dozens of failed_precondition errors and interrupted processes across roughly 1300 ticks Why: The controller dispatched deposit and process actions using a stale or mistaken belief about slot contents (it believed HeatCells were present when raw ore remained), interrupting in-flight processes and never completing the conversion before power went offline and integrity collapsed

### median survival: misc/seed-t1_nemo_econ/seed_t1_nemo_econ/nemotron_E160S130B50_replay_f3/s207_a1 (outcome loss, survival 0.24066666666666667)

The controller opened with a correct runway calculation at t=43 ("Power has the shortest runway") and a sensible two-lane split, but every trip thereafter gathered a single slot (A0 SUMMARY slots/trip={1: 5}), so the deposit rate never approached the drain rate on a 500-tick loop. From t=9 to t=3590 all three buffers fell monotonically (t=3590 20% T=1.5/50 P=2.7/50 B=10.1/50) while both agents ran power trips to zones 3 and 4 and thermal received exactly one deposit at t=861 [T 15.0->17.8]; thermal went offline at t=3852 and power joined it at t=3873. Turn use was dominated by observation (decision=175 ... observe=134, longest run 16 turns / 188 ticks at t=62-250), and in a replay arm each observe advanced the world roughly 20 ticks, so A0 idled 51.1% of survival. The terminal segment from t=3998 to t=4319 is almost pure polling of route progress while T=0.00 and power slid from 2.08 to 0.00 at t=4212, with the only action a gather at t=4266 that could never return in time. Both compactions at t=1580 and t=3489 returned "Summary unavailable.", and a slot/mechanics misreading at t=3525 ("out of range: 94.9 > 10.0") cost a further loop just before collapse; integrity fell from 100 to 0 between t=3852 and t=4332.

Notable failure (t=[3998, 4332]): With thermal already at 0.00 and power draining to 0.00, the controller issued 14 observes and one gather across the final 15 decision turns, each observe advancing ~20 simulated ticks while it narrated route progress percentages. Why: In the replay arm observation is not free: the polling itself consumed the remaining runway (power hit 0.00 at t=4212 mid-poll), and no deposit-capable action was queued, so integrity bled to 0 at t=4332.

