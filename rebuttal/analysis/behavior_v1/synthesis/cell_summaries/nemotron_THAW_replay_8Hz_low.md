# Cell nemotron|THAW|replay_8Hz|low

Units read: 15 (keeper-cell 10); wins 0/15; mean survival 0.274

## Codes (reader; mechanical in parentheses; fraction of units)

| code | reader | mechanical |
|---|---:|---:|
| ADAPT.drain_ramp_noticed | 0.13 | 0.00 |
| ADAPT.no_reassign | 0.53 | 0.00 |
| COORD.convergence | 0.13 | 0.00 |
| COORD.idle_agent | 0.40 | 1.00 |
| COORD.role_split_lane | 0.47 | 0.20 |
| COORD.symmetric | 0.53 | 0.67 |
| DEATH.integrity_bleed_slow | 0.53 | 0.00 |
| DEATH.late_error | 0.67 | 0.00 |
| DEATH.multi_lane_collapse | 0.33 | 0.27 |
| DEATH.single_lane_starvation | 0.53 | 0.60 |
| ERR.energy_stall | 0.20 | 0.13 |
| ERR.failed_precondition_any3 | 0.00 | 0.33 |
| ERR.failed_precondition_loop | 0.40 | 0.00 |
| ERR.interrupt_inflight | 0.33 | 0.20 |
| ERR.route_commit_mistake | 0.27 | 0.00 |
| ERR.slot_misread | 0.27 | 0.00 |
| ERR.stale_dispatch | 0.47 | 0.00 |
| ERR.stale_dispatch_failed | 0.20 | 0.00 |
| LAT.command_starvation | 0.20 | 0.00 |
| LAT.death_spiral | 0.47 | 0.00 |
| LAT.idle_while_deliberating | 0.33 | 0.47 |
| LAT.recovered_then_relapsed_lane | 0.20 | 0.00 |
| META.harness_blamed | 0.07 | 0.00 |
| META.mechanics_misbelief | 0.60 | 0.00 |
| META.plan_explicit | 0.73 | 0.00 |
| META.priority_named_not_acted | 0.33 | 0.00 |
| META.state_error | 0.27 | 0.00 |
| META.summary_unavailable | 0.53 | 0.53 |
| STRAT.batch1 | 0.87 | 0.87 |
| STRAT.batch4 | 0.20 | 0.07 |
| STRAT.batch_shrink_under_pressure | 0.13 | 0.00 |
| STRAT.lane_neglect | 0.60 | 0.00 |
| STRAT.reactive_refill | 0.33 | 0.00 |
| STRAT.serial_lane_rescue | 0.13 | 0.00 |
| STRAT.single_lane_cycling | 0.20 | 0.00 |
| STRAT.stationary_coast | 0.20 | 0.00 |
| STRAT.terminal_coast | 0.07 | 0.00 |
| TURN.get_rules_as_clock | 0.07 | 0.00 |
| TURN.observe_heavy | 0.87 | 1.00 |
| TURN.observe_loop | 0.93 | 0.93 |
| TURN.polling_inflight | 0.33 | 0.00 |
| TURN.terminal_observe_only | 0.13 | 0.00 |
| TURN.transit_polling | 0.40 | 0.00 |
| WIN.recovered_then_lost | 0.00 | 0.40 |

## Rubric verdicts (met / not_met / not_applicable)

| dimension | met | not_met | n/a |
|---|---:|---:|---:|
| R1 | 0 | 14 | 1 |
| R2 | 2 | 12 | 1 |
| R3 | 2 | 13 | 0 |
| R4 | 1 | 0 | 14 |
| R5 | 1 | 14 | 0 |
| R6 | 9 | 6 | 0 |
| R7 | 0 | 15 | 0 |
| R8 | 0 | 11 | 4 |
| R9 | 0 | 14 | 1 |
| R10 | 4 | 9 | 2 |
| R11 | 1 | 13 | 1 |
| R12 | 0 | 0 | 15 |

## Emergent codes

- EMG.provider_failure_termination (2): episode ends not from a lane going offline or reaching horizon, but from a provider_request failure ending the episode mid-run
- EMG.observe_dominated_terminal_drift (1): In the final segment before death, the controller repeatedly issues observe() turns while a critical lane drains to zero without any corrective dispatch.
- EMG.no_tool_call_burst (1): the controller repeatedly replies without any tool call across multiple decision turns in a short span, wasting decision turns without advancing the world productively.
- EMG.thermal_relapse_during_power_recovery_gather (1): The controller commits both agents to a distant gather trip to fix a newly-critical lane while the other lane is still recovering, and the trip duration itself allows the critical lane to go offline before arrival.
- EMG.route_confusion_narration (1): controller repeatedly narrates apparent routing/zone display discrepancies without correcting course, burning turns on observe.
- EMG.late_pivot_too_slow (1): the controller correctly identifies the neglected lane and dispatches a gather trip for it, but only after that lane is already offline and the round trip cannot complete before death.
- EMG.chat_leakage_output (1): the model's tool-call output is corrupted by repeated garbage tokens/glyphs instead of coherent reasoning
- EMG.single_lane_fixation (1): the controller deposits exclusively to one lane for the entire episode while a different lane silently dies
- EMG.deposit_target_input_slot_confusion (1): Controller repeatedly attempts to deposit a raw (unprocessed) resource directly, never re-processing after the first failure sequence, because it targets the input slot rather than checking output slot state.
- EMG.terminal_pure_observation (1): After the first lane goes offline the controller issues only observe turns to death, never another dispatch.
- EMG.progress_narration_polling (1): Controller spends consecutive turns narrating route progress percentages instead of dispatching, converting latency into pure travel-watching.
- EMG.mono_lane_fixation (1): Controller computes the shortest-runway lane once and then never revisits lane choice, feeding only that lane while other lanes drain to zero.

## Instrument concerns (most frequent)

- (1) The episode terminated via provider_failure at t=2719, an infrastructure event rather than a mechanics outcome, truncating the run well befo
- (1) Controller turn use table shows zero activity in the t=1800-3600 bin despite the episode ending at t=2719, suggesting the failure occurred w
- (1) All four compaction summaries are UNAVAILABLE (t=1573, t=2904, t=4349, t=5836), preventing verification of the model's stated plan across co
- (1) The terminal segment (t=6272-6568) shows only observe() turns with no paired dispatch attempts, so it is unclear from the digest alone wheth
- (1) WARNING at t=0 notes compaction #4 summary_text differs from checkpoint_input text, raising doubts about fidelity of the S.4 summary to true
- (1) provider_response truncated_output_retry at t=6230 (status=incomplete/max_output_tokens) may have truncated the reasoning that produced the 
- (1) A-1 observe() -> tool_error at t=6065 is an instrument-level anomaly (agent id -1) rather than a model action
- (1) six no_tool_call events (t=1138,4471,4509,5135,5572,6636) consumed decision turns without dispatching, inflating observe/turn ratios indepen

## Metric ideas (normalized names, count)

- observe_run_ticks_wasted (1)
- provider_failure_survival_fraction (1)
- stale_dispatch_rate (1)
- terminal_observe_run_length (1)
- runway_violation_ticks (1)
- post_recovery_relapse_gap (1)
- provider_failure_rate (1)
- runway_vs_committed_trip_duration (1)
- reasoned_priority_lag (1)
- lane_neglect_duration_thermal (1)
- offline_relapse_count (1)
- lane_runway_min_at_dispatch (1)
- compaction_summary_staleness (1)
- lane_never_served_duration (1)
- exhaustion_recovery_stall_ticks (1)

## Exemplars

### shortest loss: misc/seed-t1_nemo_env/seed_t1_nemo_env/nemotron_THAW_replay_f3/s201_a1 (outcome loss, survival 0.24372222222222223)

At t=65 the controller correctly computed lane runways and picked power as the binding lane, dispatching A0 to Z3 and A1 to Z4, but every trip thereafter gathered only one slot of CryoCrystal (gather started t=291, again t=1568), so each ~2100-tick cycle returned only 2 to 3 FuelRod against a 0.0082/tick power drain. Because this is a replay arm where each turn advances the world (t=0 E.1 latency_advanced_ticks p50=21 p90=35 max=65 over 194 turns), the 168 observe turns of 191 decisions were pure bleed: the run at t=2073-3326 spent 1253 ticks and 50 consecutive observes while A0 sat idle after the failed deposit at t=2058, leaving A0 idle 57.2% and A1 49.1% of survival. Thermal was never served once (both agents' lane_mix={'power': 2}); it crossed 25% at t=1536 and 10% at t=2989 without a single HeatCell dispatch and went offline at t=3948, with power following at t=4205. Both compactions returned "Summary unavailable." at t=1772 and t=3275, and the reasoning at t=3320 still mis-ordered urgency (calling biofilter's 12.40 buffer a ~539-tick runway) while planning only more CryoCrystal. From t=3948 to death at t=4387 the controller issued no dispatch at all, only alternating observes watching T 0.00 and P fall to 0.00.

Notable failure (t=[2058, 3370]): After A0's deposit failed at t=2058 with the message that the agent is on a route and must be in a zone to deposit, the controller responded with a 50-turn, 1253-tick observe run (t=2073-3326) and did not re-dispatch A0 until t=3370, letting thermal fall from 9.65 to 2.96 and power from 13.03 to 2.06. Why: In the replay arm each observe advances simulated time, so polling instead of correcting the mis-timed dispatch converted a recoverable precondition error into roughly 1300 ticks of unserved drain, which is what drove thermal offline at t=3948.

### median survival: misc/seed-w2_nemo_env/seed_w2_nemo_env/nemotron_THAW_replay_f3/s201_a1 (outcome loss, survival 0.2951666666666667)

The controller opened with a correct runway calculation at t=48 ("Power has the shortest runway, so I should prioritize gathering CryoCrystal") and sent both agents to cryo zones, but it then served power almost exclusively while thermal fell below 25 percent by t=1499 and below 10 percent by t=2979 with no ore trip until A0.C3 departed at t=3230. Trips were nearly all single-slot ("A0 SUMMARY cycles=5 slots/trip={1: 5}"), so with a realized gap of 112.50 ticks per decision each round trip returned only 5 units and both agents sat idle over 56 percent of the episode (t=0-5313, "idle=2996t (56.4% of survival"). Observation dominated action, 174 observes against 44 dispatches, including a 16-turn observe run at t=1753-1915 and a terminal deathwatch from t=4977 to t=5276 in which the controller polled route progress percentages while thermal read 0.00 and power slid from 2.33 to 0.00. Thermal went offline at t=4554 and was never restored; power followed at t=5246 with both agents standing in zone 1 gathering ore, and integrity reached 0.00 at t=5313. All three compactions returned "Summary unavailable." (t=1709, t=3155, t=4861), and the controller repeatedly probed process from remote zones (t=348, t=1736, t=3571) as a range test rather than moving home first.

Notable failure (t=[4977, 5276]): With thermal already offline at 0.00 and power under 2.5, the controller spent 12 of its last 15 decision turns on observe calls tracking route-progress percentages, dispatching only two single-slot gathers (t=5141, t=5223) before power also went offline at t=5246. Why: In the replay arm every turn advances the world by the controller's latency, so each observe cost roughly 11 to 39 ticks of drain; the deliberation itself consumed the remaining power runway, converting a one-lane outage into the two-lane collapse recorded at t=5313.

