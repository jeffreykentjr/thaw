# Cell luna|THAW|replay_8Hz|low

Units read: 6 (keeper-cell 4); wins 2/6; mean survival 0.820

## Codes (reader; mechanical in parentheses; fraction of units)

| code | reader | mechanical |
|---|---:|---:|
| ADAPT.drain_ramp_noticed | 0.50 | 0.00 |
| ADAPT.no_reassign | 0.17 | 0.00 |
| ADAPT.node_reassign_prompt | 0.67 | 0.00 |
| ADAPT.unlock_used | 0.67 | 0.00 |
| COORD.convergence | 0.17 | 0.00 |
| COORD.idle_agent | 0.00 | 0.83 |
| COORD.role_split_lane | 1.00 | 0.33 |
| COORD.symmetric | 0.00 | 0.33 |
| DEATH.integrity_bleed_slow | 0.33 | 0.00 |
| DEATH.late_error | 0.50 | 0.00 |
| DEATH.single_lane_starvation | 0.67 | 0.67 |
| ERR.energy_stall | 0.17 | 0.17 |
| ERR.failed_precondition_any3 | 0.00 | 0.50 |
| ERR.interrupt_inflight | 0.83 | 0.83 |
| ERR.slot_misread | 0.50 | 0.00 |
| ERR.stale_dispatch | 1.00 | 0.83 |
| LAT.command_starvation | 0.33 | 0.00 |
| LAT.death_spiral | 0.50 | 0.00 |
| LAT.idle_while_deliberating | 0.33 | 0.00 |
| LAT.thrash | 0.17 | 0.00 |
| META.mechanics_misbelief | 0.50 | 0.00 |
| META.mistake_admitted | 1.00 | 0.00 |
| META.plan_explicit | 1.00 | 0.00 |
| STRAT.bank_to_max | 0.50 | 0.00 |
| STRAT.batch1 | 0.17 | 0.17 |
| STRAT.batch4 | 1.00 | 0.83 |
| STRAT.lane_neglect | 0.67 | 0.00 |
| STRAT.multi_lane_trip | 0.50 | 0.00 |
| STRAT.reactive_refill | 1.00 | 0.00 |
| STRAT.single_lane_cycling | 0.33 | 0.00 |
| STRAT.stationary_coast | 0.33 | 0.00 |
| TURN.observe_heavy | 0.67 | 1.00 |
| TURN.observe_loop | 1.00 | 1.00 |
| TURN.polling_inflight | 0.67 | 0.00 |
| WIN.recovered | 0.33 | 0.33 |
| WIN.recovered_then_lost | 0.00 | 0.67 |

## Rubric verdicts (met / not_met / not_applicable)

| dimension | met | not_met | n/a |
|---|---:|---:|---:|
| R1 | 0 | 6 | 0 |
| R2 | 5 | 1 | 0 |
| R3 | 0 | 6 | 0 |
| R4 | 0 | 5 | 1 |
| R5 | 0 | 6 | 0 |
| R6 | 6 | 0 | 0 |
| R7 | 0 | 6 | 0 |
| R8 | 3 | 2 | 1 |
| R9 | 2 | 4 | 0 |
| R10 | 6 | 0 | 0 |
| R11 | 0 | 6 | 0 |
| R12 | 0 | 0 | 6 |

## Emergent codes

- EMG.overlong_supply_line_switch (1): controller switches a lane's primary gather node to a much farther zone as the near node depletes, increasing trip duration and delaying deposits at a critical moment.
- EMG.terminal_observe_watch (1): The controller spends the final decision turns entirely on observes, watching a lane drain to zero and integrity to zero without issuing any dispatch.
- EMG.far_node_commit_under_critical_lane (1): Sending an agent on the long Z4 round trip (about 370-415t each way) for the power resource while the power buffer is already near zero, so the lane empties during transit.
- EMG.partial_batch_on_depleted_node (1): Late trips return with 1-2 slots because the chosen node was already known to be near depletion, wasting a full round trip of simulated time.
- EMG.long_haul_overcommit (1): The controller dispatches an agent to a distant node (long round trip) for the binding lane while that lane's runway is shorter than the trip duration, causing an avoidable outage.
- EMG.terminal_observe_coast (1): Near the horizon the controller deliberately spends decision turns on observe only, to advance time without risking in-flight work.
- EMG.reserve_lane_underserved (1): One lane receives almost no deposits from the non-owning agent while the owning agent's single-lane throughput is structurally short of the lane's drain, so that lane runs perpetually near the floor.
- EMG.long_haul_route_risk (1): Controller repeatedly sends the lane-critical agent to the most distant node, so the round trip exceeds the lane's runway and the lane empties mid-transit.
- EMG.slot_walk_failure_cascade (1): After a stale process basis, the controller walks the same command across successive inventory slots, each attempt failing on already-processed slots.
- EMG.post_outage_stabilization (1): After closing an offline interval the controller shifts to shorter nearby routes and holds all lanes nonzero to the horizon without regaining integrity.
- EMG.observe_while_dying (1): controller issues repeated observe turns during a terminal integrity collapse instead of dispatching corrective action
- EMG.long_trip_beyond_runway (1): Controller dispatches a round trip whose duration exceeds the critical lane's remaining runway, so the lane empties before the haul returns.

## Instrument concerns (most frequent)

- (1) The digest's terminal segment (t=11725-11890) is dominated by observe() calls, which under replay each advance simulated time (e.g. +22t at 
- (1) A1.C7 (t=6201-6688) has an unresolved '>Z0 ?t' duration, indicating a possible table truncation or missing return-time observation.
- (1) Replay arm: every observe advances the world (E.1 latency_advanced_ticks p50=11 p90=14 max=45), so the 976 observe turns directly consumed r
- (1) 27/347 dispatches carried a STALE basis with age up to 264 ticks (E.2), so some apparent misdispatches (e.g. the t=15214 move_to with STALE(
- (1) 16 compactions at ~120k tokens each with all summaries 'summary=ok' means no truncation, but the roughly 1000-tick cadence of compaction tur
- (1) The step list was moved to a sidecar (digest_version=1.1 compressed=X), so per-dispatch STALE flags and exact command-to-action gaps could n
- (1) Replay arm: every observe advances the clock (E.1 latency_advanced_ticks p50=10 p90=14 max=34 over 1550 turns), so part of the 3458t/3928t a
- (1) Three of the four failed preconditions are flagged STALE (t=10430, t=14174, t=14279), where the basis observation showed a process in flight

## Metric ideas (normalized names, count)

- power_lane_neglect_span (1)
- interrupt_rate_per_compaction_window (1)
- critical_lane_trip_runway_ratio (1)
- nearer_live_node_forgone_share (1)
- terminal_dispatch_gap (1)
- post_outage_reserve_recovery (1)
- trip_runway_feasibility_ratio (1)
- binding_lane_deposit_share (1)
- observes_per_dispatch_by_bin (1)
- banking_overshoot_units (1)
- trip_time_vs_lane_runway_at_departure (1)
- stale_process_slot_walk_count (1)
- observe_ticks_per_deposit (1)
- post_unlock_route_shortening (1)
- offline_recurrence_count (1)

## Exemplars

### win: misc/seed-t1_luna_env/seed_t1_luna_env/luna_THAW_replay_f3/s202_a1 (outcome win, survival 1.0)

The controller ran a clean two-lane role split for most of the episode: A0 hauled ore and xenoflora for thermal/biofilter (t=28-15969, lane_mix={'thermal': 32, 'biofilter': 25, 'power': 2}) while A1 ran cryo for power exclusively (t=35-18000, lane_mix={'power': 60, 'biofilter': 1}), with four-slot batches on 13 of 16 and 12 of 17 trips. Power was the binding lane and stayed near the floor from early on (t=1891 power first < 25% of max), yet A0 banked thermal to near cap while biofilter sank (t=5393 T=46.4/50 ... B=9.3/50), and A0 contributed only two power deposits all episode. The proximate failure was a long Z4 haul for the critical lane: A1.C15 departed at t=15189 with power already under 10% since t=14693, and power hit zero at t=15813 while A1 was still on route R4, costing 43 integrity before recovery at t=16241. The controller adapted well to the thaw unlocks and node depletions, moving to Z6 ore at t=13234 and Z5 cryo at t=12670 within a service loop of node 10's depletion at t=12107, and after the outage it kept power alive with short Z5 trips (t=16430 and t=17153) to reach the horizon at t=18000 with integrity 56.7. Decision economy was poor for a replay arm: 1121 observes against 425 dispatches, a 22-turn/258-tick observe run at t=8176, 45 stale-basis dispatches, three in-flight interrupts (t=5294, t=6652, t=14448) and four failed preconditions.

Notable failure (t=[15189, 16241]): With power below 10% of cap since t=14693, the controller sent A1 on the ~750-tick Z0->Z4 round trip (A1.C15 t=15189-16429) instead of the ~380-tick Z5 loop it later used, and power went offline at t=15813 while A1 was still on route R4. Why: The distant node's runway math was not checked against the lane runway; the resulting 428-tick outage cost 43.3 integrity (100.0->56.7) and was the only integrity loss of the episode, admitted afterwards as 'Power recovery was delayed by a long Z4 haul'.

### shortest loss: misc/seed-w1_luna_env/seed_w1_luna_env/luna_THAW_replay_f3/s0_a1 (outcome loss, survival 0.4877222222222222)

Agent 0 ran thermal-heavy ore trips from Z1 while Agent 1 alternated cryo/xenoflora runs from Z3 and Z1, but power's short runway (drain 0.0082/tick, cap 25) was repeatedly outpaced by long ~200-270 tick round trips, first dipping below 25% at t=1894 and below 10% at t=3505. Power first went offline at t=5480 for 405 ticks, recovered briefly at t=5885, then cycled offline again at t=7558-7784 and finally permanently from t=8432 to the horizon at t=8779, each offline interval driving integrity down (100 at t=5480, 59.0 by t=7198, 35.1 by t=8109, 0.0 by t=8779). The terminal segment shows Agent 1 stuck processing a single cryo slot from t=8645 while the controller issued thirteen consecutive observe turns until a failed deposit attempt at t=8769 (slot empty) confirmed the fuel rod had already been misplaced or consumed, with death recorded at t=8779. Compaction summaries throughout (t=1282 through t=8626) correctly identified power as the binding constraint and even predicted worsening integrity ('Integrity may be near 17 or lower by deposit' at t=8626), but the single-slot reactive crystal runs were too slow to outrun the drain once the first offline interval began at t=5480, producing a death spiral (STRAT.lane_neglect, LAT.death_spiral) that the controller diagnosed but could not correct in time.

Notable failure (t=[8432, 8779]): Power went offline for the final time at t=8432 and never recovered before integrity reached zero at t=8779; the last deposit attempt at t=8769 failed with slot is empty. Why: Single-slot reactive crystal trips (batch=1) from Z3 were too slow relative to power's drain rate once offline processing doubled to 60 ticks, and the controller kept both agents committed to the same slow recovery loop instead of reassigning additional capacity to power.

### median survival: misc/seed-w2_luna_env/seed_w2_luna_env/luna_THAW_replay_f3/s201_a1 (outcome loss, survival 0.9144444444444444)

The controller ran a clean two-lane split for most of the episode: A0 fed thermal and biofilter with four-slot hauls (t=3030-4015 "gather x4 node10x4 cryo 20u") and A1 specialized in power cryo (t=8586-9778 "deposit x4 power [P 8.3->14.3]"), and integrity stayed at 100 until t=14526. The structural problem was that power was refilled only after it had already fallen near zero and by trips longer than its runway: power was under 10 percent from t=10709 and A1's deposits repeatedly started from P 0.6 to 1.3 (t=11139-12049 "deposit x3 power [P 0.6->8.3]"). Meanwhile biofilter was banked to cap while both other lanes were critical (t=12895-13726 "deposit x4 biofilter [B 43.1->50.0]" against the t=12568 snapshot "T=13.1/50 P=2.4/50"), and thermal fell to zero at t=14526. Latency compounded this: 967 of 1361 turns were observes (t=0 header), 54/394 dispatches were STALE (t=0 E.2), and idle spans such as t=14698-15885 "idle 561t in 5 spans" left agents waiting on the controller while power was offline from t=15218. The end was a slow bleed: power went offline again at t=16114 while both agents were mid-route and the last decision turns down to t=16456 were pure observes as integrity reached 0 at t=16460.

Notable failure (t=[14658, 16114]): With power at ~0 and thermal near zero, the controller sent A1 on the long Z0->Z3->Z4 round trip (t=14658-15870 A1.C15) that returned only two slots, then sent it out again toward Z3 (t=15871 A1.C16, aborted), so power went offline at t=15218 and again at t=16114 with no goods on hand. Why: Trip length was chosen without checking the critical lane's runway; the controller itself named this at t=15541 ("long resource trips caused Power to empty before Agent 1 returned") but repeated it, and the terminal window at t=16200-18000 contained almost only observes.

