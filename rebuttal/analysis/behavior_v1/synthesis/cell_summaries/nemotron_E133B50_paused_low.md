# Cell nemotron|E133B50|paused|low

Units read: 25 (keeper-cell 18); wins 0/25; mean survival 0.351

## Codes (reader; mechanical in parentheses; fraction of units)

| code | reader | mechanical |
|---|---:|---:|
| ADAPT.no_reassign | 0.12 | 0.00 |
| COORD.convergence | 0.16 | 0.00 |
| COORD.idle_agent | 0.40 | 0.60 |
| COORD.role_split_lane | 0.40 | 0.28 |
| COORD.role_split_stage | 0.04 | 0.00 |
| COORD.symmetric | 0.60 | 0.44 |
| DEATH.integrity_bleed_slow | 0.60 | 0.00 |
| DEATH.late_error | 0.52 | 0.00 |
| DEATH.multi_lane_collapse | 0.32 | 0.28 |
| DEATH.single_lane_starvation | 0.56 | 0.56 |
| ERR.energy_stall | 0.88 | 0.92 |
| ERR.exhaustion_retry_loop | 0.16 | 0.00 |
| ERR.failed_precondition_any3 | 0.00 | 0.68 |
| ERR.failed_precondition_loop | 0.88 | 0.00 |
| ERR.interrupt_inflight | 0.44 | 0.32 |
| ERR.process_off_station | 0.04 | 0.00 |
| ERR.route_commit_mistake | 0.40 | 0.00 |
| ERR.self_interrupt_chain | 0.04 | 0.00 |
| ERR.slot_misread | 0.16 | 0.00 |
| ERR.stale_dispatch | 0.28 | 0.00 |
| ERR.stale_dispatch_failed | 0.20 | 0.00 |
| LAT.death_spiral | 0.48 | 0.00 |
| LAT.idle_while_deliberating | 0.08 | 0.00 |
| LAT.recovered_then_relapsed_lane | 0.28 | 0.00 |
| META.harness_blamed | 0.08 | 0.00 |
| META.mechanics_misbelief | 0.64 | 0.00 |
| META.mistake_admitted | 0.48 | 0.00 |
| META.plan_explicit | 0.84 | 0.00 |
| META.priority_named_not_acted | 0.24 | 0.00 |
| META.state_error | 0.12 | 0.00 |
| META.summary_unavailable | 0.56 | 0.56 |
| STRAT.bank_to_max | 0.12 | 0.00 |
| STRAT.batch1 | 0.84 | 1.00 |
| STRAT.batch4 | 0.08 | 0.00 |
| STRAT.batch_shrink_under_pressure | 0.04 | 0.00 |
| STRAT.lane_neglect | 0.76 | 0.00 |
| STRAT.long_haul_beyond_runway | 0.04 | 0.00 |
| STRAT.multi_lane_trip | 0.04 | 0.00 |
| STRAT.reactive_refill | 0.52 | 0.00 |
| STRAT.single_lane_cycling | 0.20 | 0.00 |
| STRAT.stationary_coast | 0.12 | 0.00 |
| STRAT.terminal_coast | 0.08 | 0.00 |
| TURN.act_heavy | 0.20 | 0.40 |
| TURN.clock_use_advance | 0.40 | 1.00 |
| TURN.clock_use_wait_for | 0.44 | 1.00 |
| TURN.get_rules_as_clock | 0.04 | 0.00 |
| TURN.observe_heavy | 0.24 | 0.00 |
| TURN.observe_loop | 0.04 | 0.04 |
| TURN.polling_inflight | 0.04 | 0.00 |
| WIN.recovered_then_lost | 0.00 | 0.48 |

## Rubric verdicts (met / not_met / not_applicable)

| dimension | met | not_met | n/a |
|---|---:|---:|---:|
| R1 | 1 | 24 | 0 |
| R2 | 1 | 24 | 0 |
| R3 | 1 | 24 | 0 |
| R4 | 6 | 2 | 17 |
| R5 | 0 | 25 | 0 |
| R6 | 15 | 10 | 0 |
| R7 | 0 | 6 | 19 |
| R8 | 0 | 2 | 23 |
| R9 | 0 | 25 | 0 |
| R10 | 9 | 16 | 0 |
| R11 | 2 | 23 | 0 |
| R12 | 0 | 0 | 25 |

## Emergent codes

- EMG.phantom_agent_dispatch (2): Dispatches attributed to agent -1 (not a valid agent id) that fail as extra_tool_call or tool_error, suggesting a malformed multi-call turn.
- EMG.inert_gather_spam (2): controller repeatedly re-issues the same gather command against an exhausted/depleted node, each returning zero-tick INERT with no state change, without redirecting the agent
- EMG.energy_budget_blindness (2): The controller dispatches long trips without accounting for movement energy cost, repeatedly stranding agents at 0 energy far from the outpost.
- EMG.inert_gather_at_outpost (2): Gather issued while the agent stands at zone 0 with no gatherable node, consuming a turn and producing no work.
- EMG.exhaustion_thrash (1): agent repeatedly retries process/gather while exhausted, burning controller turns on advance_ticks/wait_for without progress
- EMG.exhaustion_recovery_polling (1): controller repeatedly issues advance_ticks/process calls to an exhausted agent, misjudging the energy threshold needed to act
- EMG.thermal_ignored_for_power_focus (1): the controller's stated plan and every observed dispatch route CryoCrystal exclusively to power, leaving thermal unserved until it drains to zero
- EMG.provider_failure_terminal (1): The episode terminates not from integrity loss or horizon but from a provider_request/provider_failure infrastructure error.
- EMG.reasoning_degeneration (1): The model's reasoning trace decays into repeated punctuation/garbage tokens or leaked unrelated content instead of task reasoning.
- EMG.wait_advance_thrash_under_exhaustion (1): Repeated alternation of wait_for and advance_ticks calls attempting to bridge an exhausted agent, none of which advance the blocking condition.
- EMG.exhaustion_death_spiral (1): both agents become simultaneously exhausted (0 energy) after thermal offline reduces energy regeneration, and the controller cannot break the loop before death.
- EMG.terminal_exhaustion_lockout (1): an agent is repeatedly gated from processing by insufficient regenerating energy in the terminal segment while the world clock is advanced around it, ending in death without further deposits

## Instrument concerns (most frequent)

- (1) All four compaction summaries returned 'Summary unavailable.' (t=2265, t=4922, t=5778, t=7120), preventing verification of plan continuity a
- (1) The paused arm still shows dispatch fail counts rising sharply in the t=5400-7200 window (fail=27), suggesting tool-surface friction (extra_
- (1) STALE flag appears once at t=6531 despite paused arm in which the world is not supposed to advance during deliberation, worth checking again
- (1) Truncated/garbled reasoning text at t=1835 and t=4222 showing repeated ellipsis patterns ('……."') before a </think> tag, suggesting provider
- (1) no_tool_call events at t=1835 and t=2723 indicate the model replied without a tool call, requiring harness fallback handling
- (1) Episode outcome is provider_failure, an infrastructure event, not a mechanics-driven win/loss; downstream survival-fraction analyses should 
- (1) Agent id -1 dispatches (E.8, E.17, E.19, E.21, E.30, E.31, E.33, E.40, E.41) indicate malformed or extra tool calls from the model that the 
- (1) R-section text at t=2680 and t=3321 shows garbled/degenerate model output and leaked unrelated content ('Agent: Agent 12345 / Role: Assistan

## Metric ideas (normalized names, count)

- exhaustion_retry_count (2)
- provider_failure_survival_fraction (2)
- offline_relapse_count (2)
- exhaustion_stall_ticks (2)
- offline_recovery_gap (1)
- single_lane_dispatch_fraction (1)
- exhaustion_recovery_turn_cost (1)
- reasoning_degeneration_flag (1)
- lane_priority_persistence_gap (1)
- exhaustion_stall_duration (1)
- energy_gated_dead_time (1)
- offline_relapse_gap (1)
- garbage_output_turn_share (1)
- simultaneous_critical_lane_count (1)
- exhaustion_loop_duration (1)

## Exemplars

### shortest loss: misc/seed-e_nemo_lo/seed_e_nemo_lo/nemotron_E133B50_paused/s201_a1 (outcome loss, survival 0.2371111111111111)

The controller opened with a correct runway calculation at t=1 ("Power has the shortest runway, so I should prioritize gathering CryoCrystal") and ran two clean parallel power cycles, both agents gathering only one slot each and depositing FuelRod by t=793 and t=1629. From t=1599 energy became the binding constraint on A1: process failed with "exhausted" at t=1599, t=1630 and again at t=3233, and after the compaction at t=1629 whose summary was "Summary unavailable." the controller effectively abandoned A0 (dispatch balance A1:2 in the t=1800-3600 bin) and drove only A1. From t=1632 onward the episode became a clock-burning loop: eight consecutive advance_ticks(100) calls, then four inert gathers at t=2432 that the controller read as success before moving home empty, repeated identically at t=4035. Thermal and power both hit zero at t=4035 with biofilter still at 10.72/50, integrity fell 93.2->0.0 over four steps (E.12), and the run ended at t=4268 with A1 still calling advance_ticks(100) at t=4236. No trip ever gathered more than one slot and no thermal or biofilter deposit was ever made (deposits by 2000/4000/8000/final=3/3/3/3).

Notable failure (t=[2432, 4035]): Twice (t=2432 and t=4035) A1 issued four identical gather(resource_type=CryoCrystal) calls that returned "ok INERT" with zero ticks elapsed and no gather started, and the controller then moved the agent back to zone 0 empty as if the gather had succeeded. Why: The controller never re-observed to verify inventory, so it converted the last two service loops into empty round trips; combined with the abandonment of A0 after t=1629 this left thermal and power with no deposits after t=1629 and produced the double-lane offline at t=4035.

### median survival: misc/seed-e_nemo_lo/seed_e_nemo_lo/nemotron_E133B50_paused/s203_a1 (outcome loss, survival 0.37783333333333335)

The controller opened with an explicit but power-first plan (t=1 "Once power is stable, shift to thermal (HeatCell from GeothermalOre)") and then ran both agents through six near-identical one-slot CryoCrystal trips to zone 3, so power rose to 29-31 while thermal fell under 25 percent by t=1603 and under 10 percent by t=3045. The first collapse came at t=2430-2450, where both agents hit zero energy with four full CryoCrystal slots and the controller burned ~30 failed turns on repeated deposit(slot=N,target=0) calls that returned "target does not accept this item type", plus two identical advance_ticks(ticks=200) probes. A partial recovery followed at t=2885-3361 with the only four-slot processing burst of the episode, but that burst banked three FuelRods into power ("deposit x3 power [P 28.0->42.4]") while thermal was at 3.7, the classic bank-to-max error. From t=4327 onward every cycle is an aborted no-gather trip: both agents walked to zone 1 at zero energy, and the model spent t=5317-5429 theorizing that "the exhausted state is persistent and doesn't wear off with time" instead of parking them at the outpost to regenerate. Thermal reached 0.00 at t=6512 and the episode was scored a loss at t=6801 with power still at 17.2 and biofilter at 4.4, a single-lane thermal starvation with the other lanes never served.

Notable failure (t=[4327, 6801]): After t=4327 both agents made three consecutive aborted trips to zone 1 with no gather ("A0.C9 Z0>Z1 448t | ABORTED no gather", "A0.C10 ... RETARGET t=5970>Z1 | ABORTED no gather", "A0.C11 Z0>Z1 ?t | ABORTED no gather"), so no resource entered the base for the final 2474 ticks while thermal ran from ~6.4 to 0.00. Why: The controller had zeroed both agents' energy by moving them at 0 energy (t=4776 "Both agents have arrived in Zone 1 with 0.0 energy (exhausted)") and then misdiagnosed the exhausted results as a persistent bug (t=5429), repeatedly walking the agents between Z0 and Z1 instead of resting them at the outpost until gather_cost energy was available; the resulting zero-yield loop is what killed thermal.

