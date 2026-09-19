# Cell nemotron|LATSTRESS|replay_8Hz|low

Units read: 35 (keeper-cell 35); wins 0/35; mean survival 0.311

## Codes (reader; mechanical in parentheses; fraction of units)

| code | reader | mechanical |
|---|---:|---:|
| ADAPT.no_reassign | 0.06 | 0.00 |
| ADAPT.node_reassign_late | 0.09 | 0.00 |
| COORD.convergence | 0.06 | 0.00 |
| COORD.idle_agent | 0.40 | 0.97 |
| COORD.role_split_lane | 0.37 | 0.20 |
| COORD.role_split_stage | 0.06 | 0.00 |
| COORD.symmetric | 0.83 | 0.54 |
| DEATH.integrity_bleed_slow | 0.49 | 0.00 |
| DEATH.late_error | 0.80 | 0.00 |
| DEATH.multi_lane_collapse | 0.91 | 0.91 |
| DEATH.single_lane_starvation | 0.06 | 0.09 |
| ERR.energy_stall | 0.03 | 0.00 |
| ERR.failed_precondition_loop | 0.03 | 0.00 |
| ERR.route_commit_mistake | 0.23 | 0.00 |
| ERR.stale_dispatch | 0.26 | 0.03 |
| LAT.command_starvation | 0.20 | 0.00 |
| LAT.death_spiral | 0.91 | 0.00 |
| LAT.idle_while_deliberating | 0.06 | 0.94 |
| LAT.reserve_management | 0.03 | 0.00 |
| META.mechanics_misbelief | 0.20 | 0.00 |
| META.mistake_admitted | 0.63 | 0.00 |
| META.plan_explicit | 0.86 | 0.00 |
| R4/STRAT.bank_to_max | 0.03 | 0.00 |
| STRAT.bank_to_max | 0.03 | 0.00 |
| STRAT.batch1 | 0.89 | 0.89 |
| STRAT.batch2 | 0.03 | 0.03 |
| STRAT.batch4 | 0.09 | 0.06 |
| STRAT.lane_neglect | 0.54 | 0.00 |
| STRAT.reactive_refill | 0.71 | 0.00 |
| STRAT.single_lane_cycling | 0.26 | 0.00 |
| TURN.act_heavy | 0.03 | 0.00 |
| TURN.observe_heavy | 0.74 | 1.00 |
| TURN.observe_loop | 0.03 | 0.03 |
| WIN.recovered_then_lost | 0.00 | 0.23 |

## Rubric verdicts (met / not_met / not_applicable)

| dimension | met | not_met | n/a |
|---|---:|---:|---:|
| R1 | 0 | 35 | 0 |
| R2 | 2 | 32 | 1 |
| R3 | 0 | 35 | 0 |
| R4 | 0 | 1 | 34 |
| R5 | 0 | 35 | 0 |
| R6 | 34 | 1 | 0 |
| R7 | 0 | 35 | 0 |
| R8 | 0 | 19 | 16 |
| R9 | 23 | 11 | 1 |
| R10 | 0 | 0 | 35 |
| R11 | 0 | 35 | 0 |
| R12 | 0 | 35 | 0 |

## Emergent codes

- EMG.single_lane_pivot_too_late (2): controller identifies a lane as critical and pivots resources to it only after another lane has already gone offline, and the pivot itself fails to prevent a second lane's collapse.
- EMG.route_confusion_narration (2): the model repeatedly narrates apparent confusion about which route/zone the agent is on despite issuing correct dispatches
- EMG.single_lane_fixation (2): Controller repeatedly dispatches both agents to gather and deposit for only one lane (power) while other lanes (thermal, biofilter) drain unattended despite being verbally flagged as critical.
- EMG.thermal_ignored_while_power_prioritized (1): controller repeatedly commits gathers only for the lane it judged worst-runway at t=40, never revisiting thermal until it is already offline.
- EMG.dual_offline_realization_lag (1): the controller narrates awareness of a second lane going offline only after both have already failed, showing decision cadence trailing world state
- EMG.observe_then_realize_offline (1): controller issues an observe turn that reveals a subsystem has already gone offline since the last check, indicating decision-latency-driven surprise.
- EMG.inert_gather_repetition (1): controller repeatedly issues gather commands that are rejected as inert (0 ticks, no gather started) instead of adapting to node/lane state
- EMG.thermal_only_fixation (1): both agents run exclusively thermal-lane trips for the entire episode despite power lane being critical and offline
- EMG.single_slot_gather_never_scaled (1): the agent gathers only 1 slot per trip across the whole episode despite having 4 slot capacity, never attempting to fill the trip
- EMG.single_lane_focus_myopia (1): Controller repeatedly targets whichever lane currently has the shortest runway while ignoring the near-term trajectory of the other lane, causing sequential rather than parallel lane rescue.
- EMG.late_lane_switch_after_dual_critical (1): controller switches gather target lane only after both original and new lane are already critical, rather than pre-emptively splitting effort.
- EMG.provider_failure_terminal_spike (1): A single provider_request->provider_failure event forces a massive latency-advanced-ticks jump that ends the episode without further agent action.

## Instrument concerns (most frequent)

- (1) The single STALE dispatch at t=805 (age=75 ticks) occurred at the exact moment the controller was trying to react to thermal criticality, so
- (1) Long idle spans (907t/909t, ~80% of survival) are partly a structural consequence of gather/process/deposit/travel durations at this tick_co
- (1) A1.C3 is recorded as 'ABORTED no gather' with a RETARGET at t=931, but the digest gives no reason code for the abort, limiting analysis of w
- (1) The R section reasoning quotes for A0/A1 at t=899-1030 reveal the model discovering its own routing mistake in real time, but the digest tru
- (1) The model's own tick-403 and tick-856 narrated buffer estimates sometimes diverge slightly from the X-step-list snapshot values at nearby ti
- (1) No compaction occurred in this short 1042-tick episode, so R10 evidence is unavailable and rated not_applicable rather than tested.
- (1) The digest's T table and A summaries show only 3 cycles per agent across 1176 ticks with batch size 1 throughout, despite the config's desig
- (1) No compaction summaries occurred (0 compactions) so R10 cannot be evaluated from this episode.

## Metric ideas (normalized names, count)

- lane_switch_lag (3)
- single_slot_batch_penalty (3)
- lane_coverage_ratio (2)
- slots_per_trip_deficit (2)
- single_lane_fixation_index (2)
- lane_priority_switch_lag (2)
- lane_pivot_lag (1)
- stale_dispatch_rate_in_critical_window (1)
- lane_revisit_latency (1)
- idle_fraction_by_agent (1)
- cycle_net_buffer_delta (1)
- decision_latency_to_offline_lag (1)
- single_lane_batch_size_persistence (1)
- inert_action_rate (1)
- idle_share_of_survival (1)

## Exemplars

### shortest loss: misc/seed-p_nemo_lat/seed_p_nemo_lat/nemotron_LATSTRESS_replay_f3/s220_a1 (outcome loss, survival 0.2714285714285714)

The episode opens with both agents observing at t=9 and t=15, then being dispatched to gather CryoCrystal at t=28 (A0 to zone 3) and t=38 (A1 to zone 4) after the controller reasoned that power had the shortest runway. Both trips never completed a gather: A0.C1 aborted at t=958 and A1.C1 aborted at t=958, coinciding with a catastrophic latency spike (E.6) that advanced the clock by 919 ticks in a single call. This spike drove both thermal and power buffers to zero simultaneously by t=958, triggering integrity collapse from 100.0 to 0.0 in one step (E.2) and terminal loss at t=950. The controller made only four decision turns total and never issued a third dispatch, leaving both agents stranded mid-transit when the world ended (E.4, E.5).

Notable failure (t=[958, 958]): A single provider_request->provider_failure event caused a 919-tick latency spike that ended the episode with both agents' move_to actions still pending and both thermal and power buffers at zero. Why: The replay clock advances by controller latency per decision; an extreme inference delay (180029.8 ms) meant the world advanced nearly the full remaining survival window in one turn, leaving no chance for either agent to complete its gather trip before both lanes drained to zero.

### median survival: misc/seed-p_nemo_lat/seed_p_nemo_lat/nemotron_LATSTRESS_replay_f3/s221_a1 (outcome loss, survival 0.3037142857142857)

The controller began with a sound runway calculation at t=36, correctly identifying power as the shortest-runway lane, but committed both agents to power-focused CryoCrystal gathering by t=334, leaving thermal unattended. By t=784 the model recognized both thermal and power were critical, but the single-slot batching and long idle spans (889t and 887t idle, 83%+ of survival) meant deposits arrived too slowly. Power went OFFLINE at t=856 and thermal followed at t=944, triggering the quadratic integrity penalty noted explicitly by the model at t=976. Despite gathering ore for both lanes after t=890, neither subsystem recovered before integrity hit zero at t=1063, killing the episode via DEATH.multi_lane_collapse.

Notable failure (t=[334, 944]): After noticing at t=334 that thermal was draining faster than expected, the controller doubled down on power-only gathering trips, leaving thermal to reach 0.0/30 offline at t=944 shortly after power itself went offline at t=856. Why: Single-slot batching (gather x1) and long idle spans between decisions (mean cycle ~340t against a ~50t loop) meant that reallocating focus to power came at the cost of ignoring thermal, and the low throughput per trip was insufficient to recover either lane once both were critical.

