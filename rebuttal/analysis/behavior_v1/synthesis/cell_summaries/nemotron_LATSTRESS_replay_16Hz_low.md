# Cell nemotron|LATSTRESS|replay_16Hz|low

Units read: 35 (keeper-cell 35); wins 0/35; mean survival 0.289

## Codes (reader; mechanical in parentheses; fraction of units)

| code | reader | mechanical |
|---|---:|---:|
| ADAPT.no_reassign | 0.03 | 0.00 |
| COORD.convergence | 0.11 | 0.00 |
| COORD.idle_agent | 0.46 | 1.00 |
| COORD.role_split_lane | 0.63 | 0.37 |
| COORD.role_split_stage | 0.03 | 0.00 |
| COORD.symmetric | 0.63 | 0.49 |
| DEATH.integrity_bleed_slow | 0.46 | 0.00 |
| DEATH.late_error | 0.86 | 0.00 |
| DEATH.multi_lane_collapse | 1.00 | 1.00 |
| ERR.energy_stall | 0.09 | 0.00 |
| ERR.failed_precondition_loop | 0.09 | 0.00 |
| ERR.route_commit_mistake | 0.17 | 0.00 |
| ERR.stale_dispatch | 0.26 | 0.11 |
| LAT.command_starvation | 0.09 | 0.00 |
| LAT.death_spiral | 0.83 | 0.00 |
| LAT.idle_while_deliberating | 0.23 | 0.97 |
| META.mechanics_misbelief | 0.51 | 0.00 |
| META.mistake_admitted | 0.29 | 0.00 |
| META.plan_explicit | 0.80 | 0.00 |
| STRAT.batch1 | 0.86 | 0.86 |
| STRAT.batch4 | 0.11 | 0.11 |
| STRAT.lane_neglect | 0.51 | 0.00 |
| STRAT.reactive_refill | 0.71 | 0.00 |
| STRAT.single_lane_cycling | 0.17 | 0.00 |
| TURN.observe_heavy | 0.69 | 1.00 |
| TURN.observe_loop | 0.03 | 0.00 |
| WIN.recovered_then_lost | 0.00 | 0.06 |

## Rubric verdicts (met / not_met / not_applicable)

| dimension | met | not_met | n/a |
|---|---:|---:|---:|
| R1 | 0 | 35 | 0 |
| R2 | 4 | 30 | 1 |
| R3 | 0 | 35 | 0 |
| R4 | 0 | 1 | 34 |
| R5 | 0 | 35 | 0 |
| R6 | 31 | 4 | 0 |
| R7 | 0 | 35 | 0 |
| R8 | 0 | 3 | 32 |
| R9 | 24 | 11 | 0 |
| R10 | 0 | 0 | 35 |
| R11 | 0 | 35 | 0 |
| R12 | 0 | 35 | 0 |

## Emergent codes

- EMG.single_trip_lifetime (3): each agent completes exactly one full gather-process-deposit cycle across the entire episode before death, never returning to gather again.
- EMG.single_slot_undersizing (2): gathers deliver only 1 slot of resource per trip despite slots=4 capacity, halving throughput relative to full batching.
- EMG.single_pass_myopia (1): controller repeatedly commits both agents to the same single lane despite a second lane's runway being comparably short, only reacting once it also fails.
- EMG.full_batch_before_return (1): Agent completes all four gather slots at the far node before beginning the return trip, even as both power and thermal buffers approach zero, rather than returning early with a partial load to make an emergency deposit.
- EMG.observe_only_status_check (1): controller repeatedly issues observe turns to poll status while agent action is already in flight and no dispatch is issued in response
- EMG.underbatched_slow_loop (1): cycles gather only 1 of 4 available slots per trip while round-trip time exceeds several drain half-lives, guaranteeing net buffer loss
- EMG.single_cycle_then_stall (1): an agent completes exactly one full gather-process-deposit cycle then never completes another dispatch before death.
- EMG.process_location_error (1): controller attempts to process resources while agent is away from the outpost station, causing a wasted decision cycle
- EMG.single_agent_monopoly (1): One agent runs all resource cycles for the entire episode while the second agent only observes and never dispatches a task.
- EMG.high_idle_fixed_gap_cycling (1): Both agents run long fixed two-slot gather-return-process-deposit cycles with very high idle fractions, driven by per-turn latency advancing time even during observe polling.
- EMG.trip_overrun_into_offline (1): an agent commits to a full gather-return round trip while a lane is already at critical low buffer, arriving too late as that lane goes offline mid-trip.
- EMG.single_slot_gather_waste (1): agent gathers only 1 of 4 available inventory slots per trip despite ample node supply, sharply reducing yield per dispatch

## Instrument concerns (most frequent)

- (1) A0.C2 cycle line has an incomplete field ('>Z0 ?t') suggesting a truncated or missing duration value in the digest.
- (1) Only 2 cycles per agent are recorded despite 31 decision turns and 15 dispatches, suggesting many turns were observes with no cycle-table en
- (1) Only one full cycle per agent is recorded in the trip/cycle table (A0.C1, A1.C1) for a 950-tick episode, so the digest may be truncating add
- (1) No deposit events appear in the E or X logs despite process actions starting at t=799 and t=839, leaving deposit outcomes for those processe
- (1) The realized gap (p50=28, p90=59, max=64 per E.1) under replay arm means every observe/dispatch decision costs substantial simulated time, a
- (1) Only 2 cycles per agent are recorded across 982 ticks, suggesting either very high idle time or truncation of trips beyond the digest's cycl
- (1) The T table cycle for A1.C2 shows '>Z0 ?t' with a missing duration value, suggesting a digest formatting gap.
- (1) Realized gap (latency_advanced_ticks p50=29, max=52) is large relative to the loop~50t design point, meaning most simulated time is consumed

## Metric ideas (normalized names, count)

- stale_dispatch_rate (3)
- single_cycle_completion_rate (2)
- slots_per_trip_deficit (2)
- cycle_to_drain_ratio (2)
- lane_switch_lag_ticks (1)
- idle_fraction_per_cycle (1)
- mid_trip_lane_criticality_override_rate (1)
- offline_onset_to_deposit_lag (1)
- slots_per_trip_under_latency (1)
- idle_to_deposit_ratio (1)
- slots_per_trip_vs_available (1)
- deposit_rate_vs_drain_gap (1)
- single_trip_lane_coverage_ratio (1)
- in_flight_at_offline_flag (1)
- post_deposit_runway_margin (1)

## Exemplars

### shortest loss: misc/seed-p_nemo_lat/seed_p_nemo_lat/nemotron_LATSTRESS_replay_f4/s212_a1 (outcome loss, survival 0.2714285714285714)

Both agents launched a single symmetric 4-slot gathering cycle at t=66 and t=83, respectively, and did not return to the outpost until roughly t=629-663, well after power's buffer had already crossed critical thresholds at t=447 and t=583. The controller explicitly reasoned at t=65 that power had the shortest runway, yet let both agents finish a full four-gather cycle before returning, so power went OFFLINE at t=664 while agents were still mid-transit. Thermal followed it offline at t=840 while both agents were processing at the outpost, producing a multi-lane collapse (t=840-950) that dragged integrity from 100 to 0 by t=950. The episode ended in loss at t=950 with both thermal and power offline, the two subsystems that had been neglected during the long single 4-slot batch cycle that began at t=66/t=83.

Notable failure (t=[447, 664]): Controller recognized at t=65 that power had the shortest runway, but committed both agents to a full four-gather-slot cycle at zones 3 and 4, delaying their return until t=629-663, by which point power had already gone offline at t=664. Why: The plan to batch four slots per trip (for efficiency) was not revised even as power crossed below 25% (t=447) and 10% (t=583) of buffer_max mid-cycle, showing the controller prioritized batch completion over reactive lane rescue despite stated awareness of the runway risk.

### median survival: misc/seed-p_nemo_lat/seed_p_nemo_lat/nemotron_LATSTRESS_replay_f4/s217_a1 (outcome loss, survival 0.2822857142857143)

The controller committed both a plan and its only active agent to power at t=85, reasoning that power's runway (~603 ticks) was shorter than thermal's (~801) and biofilter's (~1780), but thermal actually crossed its 25 percent threshold at t=522 and never received a single deposit before it went offline at t=991. Agent 1 sat idle observing from t=32 onward and never dispatched a gather, process, or deposit for the entire 988-tick survival, leaving agent 0 to run two full single-slot cycles (t=86-436 and t=437-991) that each spent over half their duration idle waiting on the controller. Two of ten dispatches were flagged STALE at t=123 and t=491, both arrival-bet gathers issued while the basis was already stale by 37 and 54 ticks respectively, symptomatic of the realized decision gap (p50=29, max=53 per E.1) outrunning the loop. By t=730 both thermal (2.48/30) and power (0.84/30 at t=690) were critical, integrity began falling at t=730, and both subsystems went offline together at t=991, killing the outpost at t=988 with a multi-lane collapse.

Notable failure (t=[85, 991]): The controller assigned its sole active agent exclusively to the power lane after a one-time runway comparison at t=85, and never revisited or split coverage to thermal, which drained unattended to offline at t=991 alongside power. Why: The plan was never updated as thermal's runway (initially longer) closed faster in real terms than expected, and agent 1 was never given a task to cover the neglected lane, producing a two-lane simultaneous collapse rather than the single-lane starvation the initial reasoning anticipated.

