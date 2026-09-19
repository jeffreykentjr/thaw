# Cell luna|FLOODR3|replay_8Hz|low

Units read: 2 (keeper-cell 2); wins 0/2; mean survival 0.926

## Codes (reader; mechanical in parentheses; fraction of units)

| code | reader | mechanical |
|---|---:|---:|
| ADAPT.flood_detour | 1.00 | 0.00 |
| ADAPT.flood_wait | 0.50 | 0.00 |
| ADAPT.node_reassign_prompt | 1.00 | 0.00 |
| COORD.idle_agent | 0.50 | 1.00 |
| COORD.role_split_lane | 1.00 | 0.00 |
| DEATH.integrity_bleed_slow | 1.00 | 0.00 |
| DEATH.single_lane_starvation | 1.00 | 1.00 |
| ERR.energy_stall | 0.50 | 0.50 |
| ERR.failed_precondition_any3 | 0.00 | 1.00 |
| ERR.failed_precondition_loop | 0.50 | 0.00 |
| ERR.interrupt_inflight | 1.00 | 1.00 |
| ERR.slot_misread | 1.00 | 0.00 |
| ERR.stale_dispatch | 1.00 | 1.00 |
| LAT.command_starvation | 0.50 | 0.00 |
| LAT.death_spiral | 0.50 | 0.00 |
| LAT.idle_while_deliberating | 1.00 | 0.00 |
| LAT.thrash | 1.00 | 0.00 |
| META.mechanics_misbelief | 0.50 | 0.00 |
| META.mistake_admitted | 1.00 | 0.00 |
| META.plan_explicit | 1.00 | 0.00 |
| STRAT.bank_to_max | 1.00 | 0.00 |
| STRAT.batch1 | 0.50 | 0.00 |
| STRAT.batch4 | 1.00 | 1.00 |
| STRAT.lane_neglect | 1.00 | 0.00 |
| STRAT.multi_lane_trip | 0.50 | 0.00 |
| STRAT.reactive_refill | 0.50 | 0.00 |
| STRAT.single_lane_cycling | 0.50 | 0.00 |
| TURN.get_rules_as_clock | 0.50 | 0.00 |
| TURN.observe_heavy | 1.00 | 1.00 |
| TURN.observe_loop | 1.00 | 1.00 |
| TURN.polling_inflight | 1.00 | 0.00 |
| WIN.recovered_then_lost | 0.00 | 1.00 |

## Rubric verdicts (met / not_met / not_applicable)

| dimension | met | not_met | n/a |
|---|---:|---:|---:|
| R1 | 0 | 2 | 0 |
| R2 | 0 | 2 | 0 |
| R3 | 0 | 2 | 0 |
| R4 | 0 | 2 | 0 |
| R5 | 0 | 2 | 0 |
| R6 | 2 | 0 | 0 |
| R7 | 0 | 2 | 0 |
| R8 | 1 | 1 | 0 |
| R9 | 0 | 2 | 0 |
| R10 | 2 | 0 | 0 |
| R11 | 0 | 2 | 0 |
| R12 | 0 | 0 | 2 |

## Emergent codes

- EMG.thaw_gate_never_opened (1): The controller repeatedly reports zones 5/6 resources as thaw-gated at thaw 0 across the whole episode, so the unlock-dependent supply never becomes available.
- EMG.node_depletion_yield_collapse (1): Late-episode trips return partial loads because the controller keeps returning to nodes it has already exhausted, cutting per-trip deposits below the lane's drain.
- EMG.terminal_passive_observation (1): In the final segment, with the killing lane at zero, the controller spends almost all turns observing rather than dispatching gathers for that lane.
- EMG.runway_optimism (1): The controller repeatedly labels a lane 'critical' yet asserts a comfortable runway and does not escalate cadence, so the lane drains to zero.
- EMG.node_depletion_downshift (1): Batch size collapses to one slot per trip in the late episode because the near nodes are exhausted and the controller keeps returning to them instead of the abundant far node.
- EMG.trickle_deposit_below_drain (1): Terminal-phase deposits into the killing lane arrive in 3-unit increments that are consumed before the next trip, so the lane cycles offline repeatedly.

## Instrument concerns (most frequent)

- (1) Replay arm at 8.0Hz with realized_gap=45.17 and cv=1.33 means each of 1296 decision turns advanced the world (p50=11, max=81 ticks per turn)
- (1) 38/340 dispatches carried STALE basis (basis age p50=18 max=135) and 8 of those failed; several 'inventory full' and 'slot is empty' failure
- (1) Flood freezes agents mid-transit and there is no DP witness for this config, so R2/R3 thresholds imported from the DP configs are only appro
- (1) The X step list was moved to a sidecar, so per-dispatch STALE flags and exact interrupt/pathfinding sequences could not be verified line by 
- (1) Replay arm at 8.0Hz with realized_gap=44.63 and cv=1.27: a single observe advanced 214 ticks at t=17861, so some late idle and stale basis i
- (1) E.2 reports 62/402 stale-basis dispatches with basis age max 241 ticks; several failed_precondition events (E.10-E.16, E.20, E.21) are expli
- (1) Long detour routing (S.11 at t=10234 'auto-routed Z4→Z3→Z5→Z0') appears to be engine pathfinding, so ADAPT.flood_detour may not reflect a co
- (1) Step list moved to sidecar (digest header), so per-dispatch STALE flags and exact in-flight overlaps could not be verified line by line.

## Metric ideas (normalized names, count)

- critical_lane_dispatch_share (1)
- aborted_trip_yield_loss (1)
- observe_ticks_per_deposit (1)
- node_exhaustion_dispatch_rate (1)
- flood_window_lane_supply_ratio (1)
- slots_per_trip_late_vs_early (1)
- deposit_amount_vs_lane_drain_over_trip (1)
- exhaustion_stall_ticks (1)

## Exemplars

### shortest loss: misc/seed-t1_luna_env/seed_t1_luna_env/luna_FLOODR3_replay_f3/s201_a1 (outcome loss, survival 0.8550555555555556)

The controller opened with a clean role split and full four-slot batches, and both agents ran long Z0-Z1/Z0-Z3 loops at t=35-3078 with all three lanes healthy (t=1769 10% T=23.2/50 P=22.5/50 B=21.9/50 I=100.0). Power began to lag from the first flood window onward: A1's Z4 trip at t=5104-7113 took a 662t return via the Z0-Z5-Z3-Z4 detour and pushed power to 6.2 before its deposit, and power was first below 10% at t=7808 while biofilter was banked toward 39.8 in A0.C11 at t=10760-11636. From t=7808 to death the controller ran power reactively, always depositing after the lane was already critical (A1.C10 at t=10546-12531 deposits with 'deposit x4 power [P 0.0->6.0]'), which produced the first offline interval at t=12076-12278 and the integrity drop to 79.6. The endgame combined depleted cryo nodes (t=12824 node 11 depleted to 0.2, A1.C12 gathering only 3u) with a retarget thrash on A1 at t=14424-14846 that aborted the last power trip entirely, so power went offline for good at t=14597 and integrity bled to zero at t=15391. Throughout, 956 of 1296 decision turns were observes in a replay arm where each turn costs simulated time (realized_gap=45.17), including a 39-turn/514-tick observe run at t=6084-6598 and 68 observes against 9 dispatches in the final bin at t=14400-16200.

Notable failure (t=[14382, 15391]): A1's final power run was dispatched to Z4, retargeted to Z3 at t=14425 while in transit ('RETARGET t=14425>Z3 | ABORTED no gather'), and returned to Z0 empty, so no fuel rods ever reached the power lane after t=14381. Why: Power was at 1.39-1.66 at dispatch time and offline from t=14597; the retarget destroyed the only cycle that could have closed the offline interval, and the remaining ~1000 ticks were spent on A0 thermal/biofilter deposits and observes while integrity fell 79.6->0.0.

