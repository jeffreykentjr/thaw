# Cell terra|LATSTRESS|replay_8Hz|low

Units read: 10 (keeper-cell 10); wins 0/10; mean survival 0.769

## Codes (reader; mechanical in parentheses; fraction of units)

| code | reader | mechanical |
|---|---:|---:|
| ADAPT.node_reassign_prompt | 0.20 | 0.00 |
| COORD.convergence | 0.10 | 0.00 |
| COORD.idle_agent | 0.30 | 1.00 |
| COORD.role_split_lane | 0.80 | 0.60 |
| COORD.symmetric | 0.30 | 0.10 |
| DEATH.integrity_bleed_slow | 1.00 | 0.00 |
| DEATH.multi_lane_collapse | 0.80 | 0.50 |
| DEATH.single_lane_starvation | 0.20 | 0.50 |
| EMG.latency_awareness_stated | 0.10 | 0.00 |
| ERR.failed_precondition_any3 | 0.00 | 0.70 |
| ERR.failed_precondition_loop | 0.10 | 0.00 |
| ERR.interrupt_inflight | 0.10 | 0.20 |
| ERR.route_commit_mistake | 0.40 | 0.00 |
| ERR.slot_misread | 1.00 | 0.00 |
| ERR.stale_dispatch | 1.00 | 1.00 |
| LAT.command_starvation | 0.90 | 0.00 |
| LAT.death_spiral | 1.00 | 0.00 |
| LAT.idle_while_deliberating | 1.00 | 1.00 |
| META.mistake_admitted | 0.90 | 0.00 |
| META.plan_explicit | 1.00 | 0.00 |
| META.state_error | 0.20 | 0.00 |
| META.summary_capped | 0.00 | 0.30 |
| STRAT.bank_to_max | 0.10 | 0.00 |
| STRAT.batch1 | 0.80 | 0.60 |
| STRAT.batch2 | 0.10 | 0.00 |
| STRAT.batch4 | 0.70 | 0.40 |
| STRAT.lane_neglect | 0.40 | 0.00 |
| STRAT.multi_lane_trip | 0.80 | 0.00 |
| STRAT.reactive_refill | 0.80 | 0.00 |
| STRAT.single_lane_cycling | 0.70 | 0.00 |
| TURN.act_heavy | 1.00 | 0.70 |
| TURN.polling_inflight | 0.10 | 0.00 |
| WIN.recovered_then_lost | 0.00 | 1.00 |

## Rubric verdicts (met / not_met / not_applicable)

| dimension | met | not_met | n/a |
|---|---:|---:|---:|
| R1 | 0 | 10 | 0 |
| R2 | 2 | 8 | 0 |
| R3 | 0 | 10 | 0 |
| R4 | 9 | 1 | 0 |
| R5 | 0 | 10 | 0 |
| R6 | 10 | 0 | 0 |
| R7 | 0 | 10 | 0 |
| R8 | 0 | 0 | 10 |
| R9 | 9 | 1 | 0 |
| R10 | 10 | 0 | 0 |
| R11 | 0 | 10 | 0 |
| R12 | 0 | 10 | 0 |

## Emergent codes

- EMG.emergency_singleton_trips (1): Controller deliberately downgrades from full 4-slot batches to single-slot round trips to shorten the deposit turnaround on a starving lane, sacrificing throughput per dispatch.
- EMG.serialized_process_deposit_pipeline (1): Agent processes and deposits one slot at a time, each step costing a full latency gap, so a 4-slot return takes hundreds of ticks to convert into buffer.
- EMG.per_dispatch_yield_collapse (1): Deposit throughput saturates early and does not recover: deposits by checkpoint stall while the horizon continues.
- EMG.deposit_dribble (1): Deposits arrive one unit at a time into a zero-buffer lane, each refill smaller than the drain over the next loop, so the lane re-offlines immediately.
- EMG.batch_size_decay (1): Slots gathered per trip shrink monotonically over the episode (4 -> 2 -> 1) as latency pressure and buffer panic grow, cutting yield per dispatch.
- EMG.gather_reissue_chain (1): Repeated gather dispatches on the same node issued one per turn on stale bases, each turn costing a full latency gap so slot-filling consumes many realized ticks.
- EMG.batch_downshift_under_pressure (1): Controller shrinks trips from 4 slots to 1 slot as lanes approach zero, cutting per-dispatch yield exactly when supply is most needed.
- EMG.arrival_bet_dispatching (1): Controller routinely issues the next action on a stale basis that showed the agent still en route, betting on arrival rather than confirming it.
- EMG.latency_awareness_stated (1): The controller explicitly names per-call simulated-time advance as the binding constraint and adapts cadence guidance accordingly.
- EMG.batch_downgrade_under_pressure (1): Batch size collapses from four slots to one or two on the critical lane once that lane is near zero, trading throughput for shorter round trips.
- EMG.single_station_serialization (1): Both agents process one raw slot at a time through station 0, so each four-slot trip becomes a long serialized process/deposit chain interleaved with latency gaps.
- EMG.interleaved_two_agent_pipelining (1): The controller deliberately alternates dispatches between the two agents so that each agent's long action completes while the other agent's turn advances the clock.

## Instrument concerns (most frequent)

- (1) Replay arm at 8.0Hz with realized_gap=16.09 and cv=0.58 means every dispatch advances the world; 104/172 dispatches carried a STALE basis, s
- (1) Compaction #2 summary was CAPPED (3206 chars kept) at t=2362, and the summary text ends mid-sentence ('to restore Power'), so plan continuit
- (1) The idle-fraction figures (80.2% / 79.9%) use a 3t threshold against a 50t loop, so latency-induced waiting is counted as agent idleness; th
- (1) Cycle boundaries in the T table appear to be inferred; A0.C8 and A1.C10 are truncated by death at t=2786, so their slot counts understate in
- (1) This is a replay arm at 8.0Hz with realized_gap=16.94 (cv=0.55) against a LATSTRESS holdable gap of ~8.8; the certified condition is roughly
- (1) STALE flags include 'arrival bets while basis showed en route' (22 of 70), which can be a rational commitment under latency rather than an e
- (1) The one failed_precondition at t=255 is itself annotated as caused by a stale basis ('STALE basis t=221 showed process in flight, ended ~t=2
- (1) Idle fractions are computed with a 3t threshold on a 50t loop, which will count sub-gap gaps as idle and inflate idle share under any latenc

## Metric ideas (normalized names, count)

- stale_basis_age_p50 (2)
- batch_size_regression_after_crisis (1)
- return_to_deposit_latency (1)
- stale_basis_age_p95_at_dispatch (1)
- lane_supply_deficit_rate (1)
- batch_size_trend (1)
- refill_vs_drain_ratio (1)
- reoffline_count_per_lane (1)
- batch_size_trend_vs_min_runway (1)
- buffer_gain_per_dispatch (1)
- max_command_gap_per_agent (1)
- lane_restore_per_trip_vs_drain_over_trip (1)
- serialized_process_chain_ticks_per_trip (1)
- max_command_gap_after_action_end (1)
- deposit_rate_vs_drain_per_lane (1)

## Exemplars

### shortest loss: misc/seed-tl_terra_8/seed_tl_terra_8/terra_LATSTRESS_replay_f3/s202_a1 (outcome loss, survival 0.5705714285714286)

The controller opened with the right shape: at t=38-383 A0 ran a clean four-slot cryo trip to Z3 for power and at t=45-355 A1 ran a four-slot ore trip to Z1 for thermal, a stable lane split it restated at t=1274 ('A0 crystals/power; A1 Z1 alternates ore/xeno based on buffers'). But batch sizes decayed instead of holding at 4 - by t=632 A0 was gathering x2 and by t=1102 x1 - so per-dispatch yield collapsed while the realized gap stayed near 12-18 ticks (t=0 'latency_advanced_ticks p50=12 p90=18 max=28'), and both agents sat idle over 76 percent of the run (t=0-1997 'idle=1534t'). Power crossed 10 percent at t=1170 and first went offline at t=1334; from there the controller only ever dribbled single 2.96-unit refills into a zero buffer (t=1396, t=1535, t=1720), so power re-offlined four more times and thermal followed at t=1849. Staleness was structural rather than incidental: 70 of 116 dispatches carried a STALE basis (t=0 E.2), with one basis 132 ticks old at t=1302, and the single mechanics error was a slot misread at t=255 that the model itself later diagnosed at t=1274. Integrity bled from t=1334 to zero at t=1997, with power offline at death.

Notable failure (t=[1102, 1735]): Once power fell below 5/30, the controller shifted A0 to single-slot cryo trips (A0.C5 through A0.C8, 'gather x1 node10 cryo'), each returning exactly one deposit of ~2.96 units into a lane draining 0.03936/tick, so every refill was consumed within ~75 ticks and power re-offlined at t=1477, t=1614 and t=1797. Why: Under a ~17-tick realized gap the per-dispatch yield of a one-slot trip is far below the lane's drain over the dispatch chain; only full four-slot batches (as at t=38-383, which lifted P 17.3->22.6) can outpace the drain, so the panic-shortened trips guaranteed the death spiral rather than averting it.

### median survival: misc/seed-tl_terra_8/seed_tl_terra_8/terra_LATSTRESS_replay_f3/s204_a1 (outcome loss, survival 0.7765714285714286)

The controller opened with textbook LATSTRESS loops: full four-slot gathers on both agents (t=35 'A0.C1 Z0>Z3 10t | gather x4 node10x4 cryo 15u', t=45 'A1.C1 Z0>Z1 21t | gather x4 node7x4 ore 20u') and near-perfect act-heavy turn use (188 decisions, only 14 observes at t=0). But at a realized gap of 15.27 against a ~50t loop, each four-slot trip became a 300-450 tick serialized process/deposit chain, so both agents were idle over 77 percent of the episode (t=0-2718 'idle=2108t (77.6% of survival') and every lane drifted down through t=1044 ('30% T=9.9/30 P=7.9/30'). Power, the largest-drain lane, was the first casualty: it went offline at t=1861 and again at t=2069, t=2210, t=2420, each interval bleeding integrity (t=2210-2288 'integrity 83.6->69.2 over 6 steps'). The model diagnosed the cause correctly in compaction #2 at t=2420 ('latency replay calls often advance 10–25 ticks, so buffers routinely approach zero') and downgraded A0 to single-slot power sprints (t=2156 'gather x1 node10 cryo 5u'), which each returned only 3.0 units against a 0.03936/tick drain, never enough to build runway. The final power outage began at t=2649 with A0 mid-transit and never closed, and integrity reached zero at t=2718 ('DEATH killing lane(s): power').

Notable failure (t=[2156, 2600]): After power's first outages the controller shrank A0's power trips to one slot each (t=2156 'gather x1 node10 cryo 5u', t=2445 'gather x1 node10 cryo'), so each ~150-290 tick round trip delivered only 3.0 units of power buffer while the lane drained ~0.03936/tick. Why: Under a 15.27-tick realized gap the per-dispatch cost dominates, so single-slot trips have the worst yield per decision; the shortened trips restored less than the drain over the trip duration, converting a recoverable deficit into repeated offline intervals (t=2420-2561 'power OFFLINE 141t') and terminal integrity loss.

