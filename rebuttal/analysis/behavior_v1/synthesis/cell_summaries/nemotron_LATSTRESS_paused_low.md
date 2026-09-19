# Cell nemotron|LATSTRESS|paused|low

Units read: 19 (keeper-cell 12); wins 2/19; mean survival 0.614

## Codes (reader; mechanical in parentheses; fraction of units)

| code | reader | mechanical |
|---|---:|---:|
| ADAPT.no_reassign | 0.05 | 0.00 |
| ADAPT.node_reassign_late | 0.11 | 0.00 |
| ADAPT.node_reassign_prompt | 0.11 | 0.00 |
| COORD.convergence | 0.26 | 0.00 |
| COORD.idle_agent | 0.21 | 0.68 |
| COORD.role_split_lane | 0.53 | 0.11 |
| COORD.second_agent_not_reassigned | 0.05 | 0.00 |
| COORD.symmetric | 0.32 | 0.53 |
| DEATH.integrity_bleed_slow | 0.53 | 0.00 |
| DEATH.late_error | 0.21 | 0.00 |
| DEATH.multi_lane_collapse | 0.32 | 0.37 |
| DEATH.single_lane_starvation | 0.21 | 0.16 |
| ERR.energy_stall | 0.84 | 0.95 |
| ERR.exhaustion_retry_loop | 0.16 | 0.00 |
| ERR.failed_precondition_any3 | 0.00 | 0.89 |
| ERR.failed_precondition_loop | 0.79 | 0.00 |
| ERR.interrupt_inflight | 0.42 | 0.53 |
| ERR.route_commit_mistake | 0.32 | 0.00 |
| ERR.self_interrupt_chain | 0.05 | 0.00 |
| ERR.slot_misread | 0.16 | 0.00 |
| ERR.stale_dispatch | 0.42 | 0.05 |
| ERR.stale_dispatch_failed | 0.16 | 0.00 |
| ERR.stale_slot_deposit_failure | 0.05 | 0.00 |
| LAT.death_spiral | 0.32 | 0.00 |
| LAT.deposit_dribble_below_drain | 0.05 | 0.00 |
| LAT.idle_while_deliberating | 0.11 | 0.00 |
| LAT.recovered_then_relapsed_lane | 0.11 | 0.00 |
| META.harness_blamed | 0.11 | 0.00 |
| META.mechanics_misbelief | 0.79 | 0.00 |
| META.mistake_admitted | 0.37 | 0.00 |
| META.plan_explicit | 0.42 | 0.00 |
| META.priority_named_not_acted | 0.05 | 0.00 |
| META.state_error | 0.11 | 0.00 |
| META.summary_capped | 0.00 | 0.05 |
| META.summary_unavailable | 0.63 | 0.63 |
| STRAT.bank_to_max | 0.32 | 0.00 |
| STRAT.batch1 | 0.74 | 1.00 |
| STRAT.batch4 | 0.26 | 0.00 |
| STRAT.batch_shrink_under_pressure | 0.11 | 0.00 |
| STRAT.lane_neglect | 0.42 | 0.00 |
| STRAT.multi_lane_trip | 0.16 | 0.00 |
| STRAT.node_overharvest_depletion | 0.21 | 0.00 |
| STRAT.reactive_refill | 0.16 | 0.00 |
| STRAT.single_lane_cycling | 0.05 | 0.00 |
| STRAT.stationary_coast | 0.16 | 0.00 |
| TURN.act_heavy | 0.26 | 0.74 |
| TURN.clock_use_advance | 0.32 | 0.95 |
| TURN.clock_use_wait_for | 0.32 | 1.00 |
| TURN.no_tool_storm | 0.05 | 0.00 |
| TURN.observe_heavy | 0.26 | 0.00 |
| TURN.observe_loop | 0.11 | 0.11 |
| WIN.recovered | 0.11 | 0.11 |
| WIN.recovered_then_lost | 0.00 | 0.21 |

## Rubric verdicts (met / not_met / not_applicable)

| dimension | met | not_met | n/a |
|---|---:|---:|---:|
| R1 | 4 | 12 | 1 |
| R2 | 1 | 16 | 0 |
| R3 | 5 | 12 | 0 |
| R4 | 0 | 8 | 9 |
| R5 | 0 | 17 | 0 |
| R6 | 13 | 4 | 0 |
| R7 | 0 | 7 | 10 |
| R8 | 0 | 2 | 15 |
| R9 | 0 | 17 | 0 |
| R10 | 4 | 13 | 0 |
| R11 | 4 | 12 | 1 |
| R12 | 1 | 16 | 0 |

## Emergent codes

- EMG.provider_failure_termination (2): episode ends not from mechanics but from an external provider/infra failure event that terminates the trace.
- EMG.node_depletion_forced_lane_switch (1): the agent switches away from a depleted node's lane to a different resource/lane rather than waiting or moving to another node of the same resource.
- EMG.phantom_exhaustion_confusion (1): the model repeatedly narrates confusion about an agent showing energy but being marked exhausted, retrying the same action many times.
- EMG.terminal_advance_loop (1): In the terminal segment the controller repeatedly issues advance_ticks/wait_for that return pending or exhausted while integrity bleeds to zero, with no successful gather/process/deposit.
- EMG.no_tool_call_chat_leakage (1): the controller replies with conversational chit-chat rather than a tool call during a live decision turn.
- EMG.exhaustion_wait_for_ticks_escalation (1): the controller escalates wait_for tick arguments exponentially (5,10,30,60,120,...,3500+) while an agent remains exhausted, never resolving the underlying condition.
- EMG.exhausted_status_confusion (1): the controller repeatedly re-attempts an action believing an 'exhausted' rejection is a display bug rather than a true energy gate, wasting many turns.
- EMG.instrument_garbled_reasoning (1): Model output devolves into repeated non-linguistic filler tokens across multiple decision turns, producing no actionable content.
- EMG.exhaustion_death_march (1): Agent repeatedly attempts the same gather-process cycle at zero energy for many cycles, each attempt failing with 'exhausted', with no route corrected and no rest strategy adopted.
- EMG.wait_for_noop_on_exhaustion (1): controller issues wait_for/advance_ticks repeatedly on an exhausted agent without effect because exhaustion blocks the action, wasting decision turns without advancing meaningfully
- EMG.inert_gather_spam (1): Controller repeatedly issues gather calls that the harness accepts as ok but which advance zero ticks and start no gather, burning decision turns without world progress.
- EMG.degenerate_generation (1): Model emits non-task token garbage or empty replies instead of a tool call, wasting decision turns.

## Instrument concerns (most frequent)

- (1) Compaction #6 at t=1450 produced a 1-character summary, effectively erasing plan continuity at a critical juncture just before the biofilter
- (1) Provider truncation occurred at t=675 ('provider_response -> truncated_output_retry status=incomplete/max_output_tokens'), and garbled/non-E
- (1) Multiple A-1 (agent id -1) extra_tool_call and tool_error entries (t=156, t=158, t=195, t=266, t=292, t=313, t=367, t=387, t=404, t=432, t=1
- (1) WARNING compaction #8: summary_text differs from checkpoint_input text (t=0-1527 header) suggests a compaction/state-sync discrepancy at the
- (1) The digest shows many no_tool_call events (E.11, E.32, E.33, E.38, E.58, E.60, E.67, E.74, E.133) which may reflect harness/tool-surface iss
- (1) A-1 tool_error entries (t=414 E.34, t=1278 E.122, E.135) indicate malformed or agent-id-less dispatches attributable to the harness/tool int
- (1) t=2143 and t=2207 CTRL thinking lines show the model producing conversational chat ('ready to help with anything you need... How's your day 
- (1) Repeated A-1 (agent id -1) extra_tool_call events (t=416, t=1313, t=2056, t=2301, t=2321) suggest malformed or misrouted dispatches at the h

## Metric ideas (normalized names, count)

- exhausted_dispatch_count (2)
- exhaustion_retry_count (2)
- provider_failure_rate (2)
- exhaustion_confusion_turns (1)
- lane_pivot_lag (1)
- lane_switch_count (1)
- exhausted_dispatch_fraction (1)
- repeated_failed_wait_run_length (1)
- self_interrupt_run_length (1)
- exhausted_misbelief_turns (1)
- offline_interval_count_and_total_duration (1)
- consecutive_exhausted_failures (1)
- garbled_output_turn_count (1)
- exhaustion_recovery_ticks_per_cycle (1)
- node_depletion_to_batch_shrink_lag (1)

## Exemplars

### win: misc/nemofix-lat/nemofix_lat/nemotron_LATSTRESS_paused/s204_a1 (outcome win, survival 1.0)

The controller established a clean dual-agent lane split early (t=175, 'Power Priority Focus... Agent 0 primarily handles GeothermalOre... Thermal Maintenance') and cycled steadily through the first ~850 ticks with power, thermal, and biofilter all rising toward full (t=851, 'Power: 96.0%'). A deposit-slot misdiagnosis stalled biofilter servicing for roughly 250 ticks (t=871-915, repeated 'target does not accept this item type') that the model wrongly attributed to targeting logic rather than a stalled slot. Agent energy management collapsed under a persistent 'exhausted' misbelief starting around t=273-3336, where the model repeatedly treated true energy gating as a display bug, producing dozens of futile process/wait_for retries (t=1429, 'wait_for(max_ticks=10) x44'). This drained the controller's effective throughput just as the power lane's runway shortened, and power first went offline at t=2369 ('power OFFLINE (buffer 0.00)'), cycling offline/online seven more times through t=3499 while integrity bled from 100 to 5.65 by t=3500. The episode nonetheless reached the horizon as a win, but only barely, with power still offline at the final tick (t=3499, 'power OFFLINE (buffer 0.00) | agents: A0 Z0 move, A1 R3>Z0@0.90 move:pending').

Notable failure (t=[858, 961]): Agent 0's biofilter deposit repeatedly failed with 'target does not accept this item type' for over 100 ticks and dozens of retries, while the model misdiagnosed the cause as wrong subsystem targeting rather than a stale/blocked slot state. Why: The mechanics misbelief about deposit targeting (subsystem ordering thermal=0/power=1/biofilter=2) burned controller turns without resolving the underlying issue, consuming decision budget that could have gone to power lane servicing just before power's runway ran out.

### shortest loss: misc/nemofix-lat/nemofix_lat/nemotron_LATSTRESS_paused/s202_a1 (outcome loss, survival 0.4362857142857143)

The controller assigned power to be maintained first, driving power buffer to near-max by t=99, but then pivoted to a thermal-only loop from t=100 onward and never returned to power, so power drained unchecked and went OFFLINE at t=874 while agents were mid-transit. From t=670 onward gathers on the two thermal nodes shrank from 4-slot trips to single-slot trips as nodes 7 and 9 depleted (t=476, t=584), and both agents entered a slow single-unit cycling pattern that failed to outpace thermal drain, let alone revisit power at all after t=100. Integrity declined continuously from t=874 to t=1527 (E.52-E.143), and by t=1278 both agents were repeatedly exhausted, generating a long chain of failed process/deposit/wait_for calls (E.99-E.132) as energy regen slowed to 25% with power offline. The final 250 ticks (t=1278-1527) show the controller cycling exhausted agents through gather/process/deposit failures and stale dispatches (t=1489, t=1525) with no power deposits ever resumed, and the episode ended in a multi-hundred-tick death spiral culminating in integrity floor 0.00 and DEATH killing lane power at t=1527.

Notable failure (t=[100, 1527]): After building power to near-full at t=99, the controller never dispatched another power-lane gather or deposit for the remainder of the episode, running an exclusively thermal loop while power drained to zero and stayed offline until death. Why: The compaction summaries (t=117 through t=1278) repeatedly restate a thermal-only plan ('I am maintaining the thermal subsystem... Agent 0 handles gathering and processing, Agent 1 does the same') and only note power/biofilter as 'still operational' without ever redirecting an agent to the power nodes (Z3/Z4), so the lane_neglect ran unchecked from t=670 (power first < 10%) to t=1527 (death).

### median survival: misc/seed-tl_nemo2/seed_tl_nemo2/nemotron_LATSTRESS_paused/s204_a1 (outcome loss, survival 0.6517142857142857)

This paused LATSTRESS episode ran a one-slot-per-trip economy from the start: A0's first cycle at t=2 gathered only 5 units of cryo and its summary over the whole run reports slots/trip={0: 6, 1: 23, 2: 1}, far below the DP's four-slot batches, so total deposits froze at 38 by t=2000. Energy, not planning, was the proximate bottleneck: from t=255 onward the log is dominated by 'exhausted [agent is exhausted]' process attempts (e.g. t=1273) interleaved with advance_ticks recoveries, and both agents idled about half the run (A0 idle=1001t, A1 idle=1121t). Mechanics errors compounded the loss: a long same-args deposit(slot=1) loop at t=805-832 with an empty inventory, out-of-range process attempts at t=1116-1117 while still in zone 3, and three repeated inert gathers at t=608, with 88 failed turns overall. From t=1799 both agents entered an empty-shuttle pattern of Z0>Z4 trips with 'ABORTED no gather', so power hit zero at t=2143 and thermal at t=2256; the terminal segment shows the controller still moving agents out to zone 4 at t=2164 and back at t=2192 with no gather completed. Death came at t=2281 with integrity floor 63.52 and killing lanes thermal and power, and all eight compaction summaries were 'Summary unavailable.' so no plan persisted across context resets.

Notable failure (t=[2143, 2281]): After power went OFFLINE at t=2143 the controller sent both agents to zone 4 at t=2164-2165 while they were nearly exhausted, then had to recall both to the outpost at t=2192-2193 without a single gather, spending the entire post-offline window on empty travel and energy regeneration. Why: The dispatch ignored the agents' energy state (R.633: 'Both agents are now at zone 4 but exhausted (0.0 energy)'), so the only window in which a FuelRod deposit could have closed the power outage was consumed by transit, and thermal also drained to zero at t=2256.

