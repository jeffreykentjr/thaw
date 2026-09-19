# Cell nemotron|E133B50|paused|high

Units read: 22 (keeper-cell 15); wins 0/22; mean survival 0.444

## Codes (reader; mechanical in parentheses; fraction of units)

| code | reader | mechanical |
|---|---:|---:|
| ADAPT.no_reassign | 0.05 | 0.00 |
| COORD.convergence | 0.05 | 0.00 |
| COORD.idle_agent | 0.68 | 0.73 |
| COORD.role_split_lane | 0.68 | 0.32 |
| COORD.symmetric | 0.18 | 0.18 |
| DEATH.integrity_bleed_slow | 0.45 | 0.00 |
| DEATH.late_error | 0.64 | 0.00 |
| DEATH.multi_lane_collapse | 0.41 | 0.45 |
| DEATH.single_lane_starvation | 0.32 | 0.32 |
| ERR.energy_stall | 0.64 | 0.73 |
| ERR.exhaustion_retry_loop | 0.09 | 0.00 |
| ERR.failed_precondition_any3 | 0.00 | 0.95 |
| ERR.failed_precondition_loop | 0.77 | 0.00 |
| ERR.interrupt_inflight | 0.18 | 0.05 |
| ERR.process_off_station | 0.05 | 0.00 |
| ERR.route_commit_mistake | 0.45 | 0.00 |
| ERR.slot_misread | 0.27 | 0.00 |
| ERR.stale_dispatch | 0.14 | 0.00 |
| ERR.stale_dispatch_failed | 0.05 | 0.00 |
| LAT.death_spiral | 0.18 | 0.00 |
| LAT.idle_while_deliberating | 0.00 | 0.05 |
| LAT.recovered_then_relapsed_lane | 0.09 | 0.00 |
| META.mechanics_misbelief | 0.55 | 0.00 |
| META.mistake_admitted | 0.18 | 0.00 |
| META.plan_explicit | 0.82 | 0.00 |
| META.priority_named_not_acted | 0.23 | 0.00 |
| META.state_error | 0.05 | 0.00 |
| META.summary_unavailable | 0.55 | 0.55 |
| STRAT.batch1 | 0.68 | 0.95 |
| STRAT.batch2 | 0.09 | 0.00 |
| STRAT.batch4 | 0.18 | 0.00 |
| STRAT.batch_shrink_under_pressure | 0.27 | 0.00 |
| STRAT.energy_gated_dispatch | 0.05 | 0.00 |
| STRAT.lane_neglect | 0.41 | 0.00 |
| STRAT.lane_never_served | 0.05 | 0.00 |
| STRAT.multi_lane_trip | 0.18 | 0.00 |
| STRAT.node_overharvest_depletion | 0.14 | 0.00 |
| STRAT.reactive_refill | 0.45 | 0.00 |
| STRAT.single_lane_cycling | 0.18 | 0.00 |
| TURN.act_heavy | 0.36 | 0.95 |
| TURN.clock_use_advance | 0.27 | 0.82 |
| TURN.clock_use_wait_for | 0.41 | 0.95 |
| TURN.observe_heavy | 0.09 | 0.05 |
| WIN.recovered_then_lost | 0.00 | 0.64 |

## Rubric verdicts (met / not_met / not_applicable)

| dimension | met | not_met | n/a |
|---|---:|---:|---:|
| R1 | 2 | 19 | 1 |
| R2 | 1 | 19 | 1 |
| R3 | 3 | 18 | 0 |
| R4 | 8 | 1 | 12 |
| R5 | 0 | 20 | 1 |
| R6 | 5 | 16 | 0 |
| R7 | 1 | 3 | 17 |
| R8 | 0 | 1 | 19 |
| R9 | 0 | 20 | 1 |
| R10 | 7 | 13 | 1 |
| R11 | 0 | 18 | 3 |
| R12 | 0 | 0 | 21 |

## Emergent codes

- EMG.process_before_return (4): Controller repeatedly issues process at a resource zone before moving the agent back to the outpost, producing out-of-range failed preconditions.
- EMG.provider_failure_termination (3): Episode ends not by game mechanics but by an upstream provider/infra failure (truncated output followed by provider_failure), leaving the world mid-play with all lanes still online.
- EMG.process_at_node_misbelief (3): Controller repeatedly dispatches process while the agent is still at the resource node, generating out-of-range failed preconditions before belatedly moving home.
- EMG.single_slot_shuttle (2): After an early full-slot trip, the controller degenerates into one-slot-per-trip shuttles (gather x1, process x1, deposit x1) that deliver less than the lane drain over the round trip.
- EMG.repeated_wrong_slot_call (1): The controller repeatedly calls process on input_slot=0 station=0 when the resource's out-of-range error implies a different station/slot mismatch, without correcting the argument across many trips.
- EMG.terminal_output_truncation (1): Provider truncates model output near death, forcing retries at the exact moment fast decisions are needed.
- EMG.terminal_energy_gridlock (1): Agent stuck at outpost repeatedly attempting process/advance while exhausted, unable to break the exhausted->advance->exhausted loop before death.
- EMG.stationary_dispatch_move_pending (1): the agent's last dispatched move remains 'pending' as the lane it was meant to feed goes offline, indicating the model timed its dispatches too slowly relative to drain.
- EMG.stale_route_length_belief (1): reasoning repeatedly recomputes route distances/times mid-episode with visible confusion about which zone the agent occupies, delaying dispatch decisions.
- EMG.route_range_precondition_misuse (1): repeated process attempts fail with an 'out of range' distance error rather than a station/slot error, suggesting agent tries to process away from station 0 while still en route or at wrong zone
- EMG.stale_route_length_process_failure (1): the model repeatedly issues process() while the agent is still mid-transit, misreading route distance as 'out of range' rather than realizing the agent has not arrived
- EMG.agent_minus_one_tool_call (1): harness or model emits an invalid dispatch attributed to agent -1 (extra_tool_call)

## Instrument concerns (most frequent)

- (1) Compaction #1 at t=3678 produced an unavailable summary, removing any record of the model's plan state at that point.
- (1) Provider output truncation occurred twice in the terminal segment (t=5982, t=5998), potentially degrading decision quality exactly when inte
- (1) R section reasoning is heavily elided (middle-elided pinned texts up to 24920 chars), limiting visibility into the model's actual diagnosis 
- (1) WARNING summary survival_ticks=10524 vs trace last tick=10527, a small discrepancy between the summary and trace terminal ticks
- (1) provider_response truncated_output_retry events at t=4934 and t=9387 indicate the model's own output was cut off mid-turn, possibly affectin
- (1) A-1 wait_for(max_ticks=15) -> extra_tool_call at t=8686 suggests a malformed/instrument-side agent id artifact
- (1) Episode terminated by provider_failure (t=4682) after a truncated_output_retry (t=3699), an infrastructure/API failure rather than a game-me
- (1) Digest reasoning steps are heavily elided (middle-elided, flagged, class-abridged) per the compression note at t=0-4682, so some intermediat

## Metric ideas (normalized names, count)

- slots_per_trip_trend (4)
- failed_precondition_recurrence_rate (1)
- post_compaction_error_rate_delta (1)
- process_out_of_range_failure_rate (1)
- exhausted_dispatch_count_post_offline (1)
- named_but_unserved_lane_ticks (1)
- provider_failure_termination_flag (1)
- power_lane_batch_decay_rate (1)
- offline_recovery_persistence (1)
- consecutive_failed_precondition_rate (1)
- energy_stall_duration (1)
- stale_process_dispatch_rate (1)
- single_lane_agent_dedication_risk (1)
- off_station_process_attempt_rate (1)
- provider_failure_survival_fraction (1)

## Exemplars

### shortest loss: misc/converse-probe-nem-highv2/converse_probe_nem-highv2/nemotron_E133B50_paused/s0_a1 (outcome loss, survival 0.3333333333333333)

The episode begins with both agents dispatched from the outpost at t=0-1 to gather resources, but repeated process failures start almost immediately at t=208 and recur at t=1549, t=2208, t=2719, t=3375, t=3964, and t=5591, each with the identical 'out of range' precondition error, indicating the controller never diagnosed or fixed the underlying process-arguments mistake. Power crossed below 10% of max at t=3948 and first went offline at t=4855, staying offline for 449 ticks until t=5304 when a deposit briefly restored it. A single compaction at t=3678 produced 'Summary unavailable.', after which the controller's reasoning (visible through t=6000) continued the same failed_precondition pattern with no apparent memory repair. Power collapsed a second time at t=5862 and never recovered, with integrity draining from 33.1 at t=5862 to 0.0 by t=5999-6000, ending in death at t=6000 with the killing lane recorded as power. In the terminal segment, agent 1 was still en route to zone 3 gathering CryoCrystal at t=5982-5999 while integrity bled out, and the provider truncated the model's output twice at t=5982 and t=5998 during this critical window.

Notable failure (t=[4855, 6000]): Power buffer went offline at t=4855 for 449 ticks (recovering briefly at t=5304), then went offline again at t=5862 and never recovered before integrity hit 0 at t=6000. Why: The controller repeatedly issued a process call with the same failing arguments across the episode (t=208, t=1549, t=2208, t=2719, t=3375, t=3964, t=5591) rather than correcting the mistake, wasting turns and processing time that delayed power replenishment; meanwhile agent 1 was slow-cycling with 55.3% idle time, leaving insufficient throughput to keep power's short runway (~3049 ticks) fed once the drain outpaced deposits.

### median survival: misc/seed-w2_nemo_eff/seed_w2_nemo_eff/nemotron_E133B50_paused/s202_a1 (outcome loss, survival 0.49077777777777776)

The episode opens with correct runway arithmetic and two full four-slot trips (t=2-616 "A0.C1 Z0>Z3 231t | gather x4 CryoCrystalx4 cryo 20u" and t=3-1928 "A1.C1 Z0>Z1 278t | gather x4 GeothermalOrex3 XenofloraSample ore/xeno 20u"), but from t=1498 onward the controller collapses into one-slot shuttles ("A0.C3 ... gather x1 CryoCrystal cryo 5u"), so each ~430t round trip returns only 3 units of buffer against a combined drain that is several times larger. Buffers slide monotonically across the milestones from t=1707 "T=28.5/50 P=23.0/50" to t=7153 "T=4.2/50 P=8.3/50", with no lane ever restored above its starting level. Mechanics errors recur throughout as process dispatched from the field zone: t=1704 "out of range: 94.9 > 10.0" at Z3, t=2376 at Z1, and again at t=6928 and t=7948, each costing a decision while the lanes drain; A0 also stalls with energy near zero (t=5787 "Energy: 3.516 (very low)") producing two aborted trips at t=5182-5596 and t=5597-6721 with 743t of idle. Power flickers offline at t=8171 and is closed within a tick (t=8172 "power back ONLINE (offline since t=8171)"), but at t=8660 both thermal and power hit zero with A0 still in transit ("A0 R0>Z0@0.75 move:pending, A1 Z3 move") and integrity falls 99.9->41.8 then to 0 at t=8834. All three compactions returned "Summary unavailable." (t=1497, t=3572, t=5787), and three truncated_output_retry events (t=3572, t=5787, t=6721) mark provider-side capacity limits at effort=high.

Notable failure (t=[1498, 3573]): After the two opening four-slot trips the controller reverted to gather x1 per trip for five consecutive A0 cycles (C3 through C6 plus C11), each ~430 ticks long and returning only ~3 units of buffer, while power drain alone consumes ~3.5 units per 430 ticks and all three lanes drain simultaneously. Why: Per-trip yield fell below aggregate drain, so buffers declined monotonically from t=1707 onward and the outcome was determined long before the t=8660 double offline; the reasoning at t=1704 recomputes runways correctly but never revisits batch size, so the model diagnosed the priority lane correctly while starving every lane on throughput.

