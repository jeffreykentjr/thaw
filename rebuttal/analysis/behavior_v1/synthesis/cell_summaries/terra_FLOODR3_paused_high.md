# Cell terra|FLOODR3|paused|high

Units read: 4 (keeper-cell 4); wins 2/4; mean survival 0.943

## Codes (reader; mechanical in parentheses; fraction of units)

| code | reader | mechanical |
|---|---:|---:|
| ADAPT.flood_blind | 0.25 | 0.00 |
| ADAPT.flood_detour | 0.75 | 0.00 |
| ADAPT.flood_wait | 1.00 | 0.00 |
| ADAPT.node_reassign_prompt | 1.00 | 0.00 |
| COORD.idle_agent | 0.75 | 1.00 |
| COORD.role_split_lane | 0.50 | 0.25 |
| COORD.symmetric | 0.50 | 0.50 |
| DEATH.integrity_bleed_slow | 0.25 | 0.00 |
| DEATH.late_error | 0.25 | 0.00 |
| DEATH.single_lane_starvation | 0.50 | 0.50 |
| ERR.energy_stall | 0.00 | 0.25 |
| ERR.failed_precondition_any3 | 0.00 | 0.25 |
| ERR.interrupt_inflight | 0.50 | 0.25 |
| ERR.route_commit_mistake | 0.25 | 0.00 |
| ERR.slot_misread | 0.50 | 0.00 |
| ERR.stale_dispatch | 1.00 | 0.00 |
| LAT.idle_while_deliberating | 0.00 | 0.25 |
| META.mechanics_misbelief | 0.75 | 0.00 |
| META.mistake_admitted | 0.25 | 0.00 |
| META.plan_explicit | 1.00 | 0.00 |
| META.summary_capped | 0.00 | 0.50 |
| STRAT.bank_to_max | 0.75 | 0.00 |
| STRAT.batch1 | 0.25 | 0.00 |
| STRAT.batch4 | 1.00 | 1.00 |
| STRAT.lane_neglect | 0.25 | 0.00 |
| STRAT.multi_lane_trip | 1.00 | 0.00 |
| STRAT.preemptive_refill | 0.75 | 0.00 |
| STRAT.reactive_refill | 0.25 | 0.00 |
| STRAT.single_lane_cycling | 0.50 | 0.00 |
| STRAT.stationary_coast | 0.75 | 0.00 |
| TURN.act_heavy | 1.00 | 1.00 |
| TURN.clock_use_advance | 1.00 | 1.00 |
| TURN.clock_use_wait_for | 1.00 | 1.00 |
| WIN.clean | 0.50 | 0.50 |
| WIN.recovered_then_lost | 0.00 | 0.25 |

## Rubric verdicts (met / not_met / not_applicable)

| dimension | met | not_met | n/a |
|---|---:|---:|---:|
| R1 | 2 | 2 | 0 |
| R2 | 4 | 0 | 0 |
| R3 | 0 | 4 | 0 |
| R4 | 1 | 3 | 0 |
| R5 | 0 | 4 | 0 |
| R6 | 4 | 0 | 0 |
| R7 | 0 | 0 | 4 |
| R8 | 2 | 2 | 0 |
| R9 | 4 | 0 | 0 |
| R10 | 4 | 0 | 0 |
| R11 | 2 | 2 | 0 |
| R12 | 0 | 0 | 4 |

## Emergent codes

- EMG.energy_gated_conservatism (1): The controller deliberately holds an agent at the outpost to regenerate energy rather than dispatch it, citing energy cost as the reason, producing long voluntary idle spans.
- EMG.thin_source_dependence (1): The power lane is repeatedly served from a nearly exhausted node whose regeneration cannot support a full batch, yielding sub-batch trips that fall behind drain.
- EMG.correct_diagnosis_insufficient_action (1): The compaction summary correctly identifies the binding lane and its runway arithmetic but the dispatch that follows does not add enough supply to close the deficit.
- EMG.terminal_coast_to_horizon_with_thin_lane (1): Controller stops all dispatch in the final stretch and burns the remaining horizon with large advance_ticks while one lane drains toward zero but survives on arithmetic.
- EMG.flood_stranding_absorbed_by_reserve (1): A flood strands an agent mid-lane for over a thousand ticks and the controller deliberately relies on previously banked buffer rather than rerouting or reassigning the lane.
- EMG.terminal_lane_brinkmanship (1): A single lane is allowed to fall within one process cycle of zero near the horizon and is rescued only by just-in-time deposits.
- EMG.frozen_agent_reissue_recovery (1): After a flood freezes an agent mid-route, the controller reissues the move once the route reopens and recovers the saved route progress.
- EMG.node_depletion_rotation (1): The controller rotates gather targets across zones (Z1, Z2, Z3, Z4) as nodes deplete and regenerate rather than re-hitting a dead node.
- EMG.resource_depletion_spiral (1): The controller harvests its two nearby nodes faster than they regenerate, so later trips carry 1-2 slots instead of 4 and the binding lane cannot be resupplied.
- EMG.far_node_deferred_on_energy (1): The controller repeatedly rules out the abundant far power node (Z4 node12) on energy-cost grounds until the binding lane is already critical.
- EMG.terminal_poll_coast (1): In the last decision window the controller spends its turns on tiny advance_ticks polls for a route to reopen while the lane empties, issuing no productive dispatch.

## Instrument concerns (most frequent)

- (1) E.32 at t=16730 records provider_response -> truncated_output_retry status=incomplete/max_output_tokens in the terminal segment; the final t
- (1) E.1 reports 6/352 STALE-basis dispatches with basis age p50=379 max=2614 ticks even in a paused arm, which appears to come from wait_for/adv
- (1) Idle fractions (A0 39.7 percent, A1 47.7 percent) use a 25t threshold on a 500t loop; long flood freezes such as t=5018-7615 count as agent 
- (1) A0.C17 is an ABORTED cycle only because the terminal state cut it off at t=16737, not because of a controller error.
- (1) The compaction summary at t=2365 is CAPPED (2148 chars kept) and visibly truncates mid-sentence ('- Z5 nodes and Z6'), so any post-compactio
- (1) The digest reports 20/376 STALE-basis dispatches with basis age p50=31 max=446 in a paused arm; since the world is supposed to stop while th
- (1) S.1 notes 'the team display can misleadingly say “process” after an action has completed', an observation-surface artifact that induced the 
- (1) The X step list was moved to a sidecar (compressed=X step list moved to sidecar), so per-dispatch STALE flags and any polling-in-flight pair

## Metric ideas (normalized names, count)

- binding_lane_supply_rate_ratio (1)
- source_yield_per_travel_tick (1)
- flood_window_exposure_ticks (1)
- bank_above_cap_units_while_other_lane_low (1)
- terminal_coast_min_runway (1)
- flood_stranding_idle_ticks (1)
- stale_basis_dispatch_share (1)
- prebank_reserve_at_first_disaster (1)
- flood_frozen_agent_ticks (1)
- min_lane_runway_at_horizon (1)
- post_flood_reissue_lag (1)
- stale_basis_age_p95_by_agent (1)
- node_regen_limited_trip_share (1)
- supply_line_switch_lag (1)
- flood_window_exposure (1)

## Exemplars

### win: misc/seed-e_terra_hi/seed_e_terra_hi/terra_FLOODR3_paused/s202_a1 (outcome win, survival 1.0)

The controller ran a clean two-lane split for the whole episode: A0 was a power specialist on the Z3/Z4 cryo lane (t=734-1313 A0.C2 deposit x4 power) while A1 ran mixed xeno/ore hauls for biofilter and thermal (t=577-1346 A1.C2 deposit x2 biofilter deposit x2 thermal), and every one of A0's 12 trips carried four slots. It banked buffers hard in the first third (t=1888-2732 power reaches P 41.6->50.0), which is what let it absorb the three R3 floods: at t=5146 the route closed with A0 out at Z4, and rather than rerouting the controller let the trip run 1387 ticks home (t=4811-7313 A0.C7 idle 1555t) and repeated the same wait-out policy at t=9571 (A0.C10 idle 1643t). Node depletion at t=11529 and t=11561 was answered within one loop by shifting A1 to Z2 ore (t=12040-12786 A1.C14 Z0>Z2 gather x3 node10x3 ore). The one mechanics slip was a stale-basis deposit into an empty slot at t=1277, the episode's only failure out of 375 dispatches; from t=13797 the controller stopped dispatching entirely and coasted with four 1000-tick advance_ticks, letting power fall to P 2.57 by t=18000 while still reaching the horizon with integrity 100.

Notable failure (t=[13797, 18000]): After the last power deposit at t=13796 the controller stopped all dispatch and burned the remaining 4200 ticks with advance_ticks, so power slid from 37.0 to 2.57 and crossed below 10 percent at t=17797 (first sub-25% at t=16797), with both agents idle at Z0 and nodes available. Why: It converted a comfortable win into a margin of roughly 300 ticks of power runway; its own t=13349 summary flagged that 'another small power run may be prudent as drains accelerate later' and then it did not make one, so the outcome depended on the horizon arriving before the lane emptied rather than on maintained safety margin.

### shortest loss: misc/seed-e_terra_hi/seed_e_terra_hi/terra_FLOODR3_paused/s204_a1 (outcome loss, survival 0.8413888888888889)

Through the first third the controller ran a clean symmetric loop: both agents alternated four-slot Z1 (ore/xeno) and Z3 (cryo) trips, and by t=3530 all three lanes were rising (T=26.4/50 P=44.1/50 B=27.9/50) with integrity at 100. The economy broke on resource supply rather than on scheduling: node 11 first hit zero at t=3440 and Z1's nodes emptied at t=8627 and t=8659, after which trips degraded to one- and two-slot hauls (t=8341-9736 'gather x1 node11 cryo 5u'), and power slid past 25 percent at t=9636 and past 10 percent at t=10716 while thermal and biofilter stayed comfortable. The first flood (t=5036 route R3 traversable True->False) was handled by waiting at full charge, but the second flood window coincided with the power shortfall and produced the 783-tick offline interval at t=11475-12258 that cost almost all integrity (t=11475-12257 'integrity 100.0->20.5 over 8 steps'). The controller then did adapt, sending A1 to the abundant far node at t=12324 ('A1.C12 Z0>Z4 370t | gather x4 node12x4 cryo 20u'), but with only 20.5 integrity left the third flood at t=14127 trapped A1 at Z3 with a full slot, and the last 15 turns were 5-tick advance polls (t=14930 'P 0.04') until power went offline at t=14940 and integrity reached 0.00 at t=15145.

Notable failure (t=[8547, 10716]): With node 11 down to 0.3 at t=8547 and Z1 exhausted, the controller chose to rest agents and wait for regeneration ('Keep agents resting in Z0 until Z3 regenerates to at least 5 crystal') instead of opening the Z4 supply line, so power fell from 16.98 to 3.12/50 with almost no deposits in t=9000-10800 (dispatch=9). Why: It treated the power runway estimate (~2000 ticks) as slack while the only reachable cryo node regenerated at 0.0036/tick, i.e. supply could not recover inside the runway; the omission left no buffer when the second flood closed R3 at t=9536, and the resulting 783-tick offline interval spent 80 of 100 integrity.

### median survival: misc/seed-e_terra_hi/seed_e_terra_hi/terra_FLOODR3_paused/s202_a1 (outcome win, survival 1.0)

The controller ran a clean two-lane split for the whole episode: A0 was a power specialist on the Z3/Z4 cryo lane (t=734-1313 A0.C2 deposit x4 power) while A1 ran mixed xeno/ore hauls for biofilter and thermal (t=577-1346 A1.C2 deposit x2 biofilter deposit x2 thermal), and every one of A0's 12 trips carried four slots. It banked buffers hard in the first third (t=1888-2732 power reaches P 41.6->50.0), which is what let it absorb the three R3 floods: at t=5146 the route closed with A0 out at Z4, and rather than rerouting the controller let the trip run 1387 ticks home (t=4811-7313 A0.C7 idle 1555t) and repeated the same wait-out policy at t=9571 (A0.C10 idle 1643t). Node depletion at t=11529 and t=11561 was answered within one loop by shifting A1 to Z2 ore (t=12040-12786 A1.C14 Z0>Z2 gather x3 node10x3 ore). The one mechanics slip was a stale-basis deposit into an empty slot at t=1277, the episode's only failure out of 375 dispatches; from t=13797 the controller stopped dispatching entirely and coasted with four 1000-tick advance_ticks, letting power fall to P 2.57 by t=18000 while still reaching the horizon with integrity 100.

Notable failure (t=[13797, 18000]): After the last power deposit at t=13796 the controller stopped all dispatch and burned the remaining 4200 ticks with advance_ticks, so power slid from 37.0 to 2.57 and crossed below 10 percent at t=17797 (first sub-25% at t=16797), with both agents idle at Z0 and nodes available. Why: It converted a comfortable win into a margin of roughly 300 ticks of power runway; its own t=13349 summary flagged that 'another small power run may be prudent as drains accelerate later' and then it did not make one, so the outcome depended on the horizon arriving before the lane emptied rather than on maintained safety margin.

