# Cell terra|THAW|replay_16Hz|low

Units read: 10 (keeper-cell 10); wins 0/10; mean survival 0.746

## Codes (reader; mechanical in parentheses; fraction of units)

| code | reader | mechanical |
|---|---:|---:|
| ADAPT.drain_ramp_noticed | 0.20 | 0.00 |
| ADAPT.no_reassign | 0.20 | 0.00 |
| ADAPT.node_reassign_late | 0.30 | 0.00 |
| ADAPT.node_reassign_prompt | 0.20 | 0.00 |
| ADAPT.unlock_used | 0.70 | 0.00 |
| COORD.idle_agent | 0.00 | 1.00 |
| COORD.role_split_lane | 1.00 | 0.30 |
| COORD.symmetric | 0.10 | 0.20 |
| DEATH.integrity_bleed_slow | 0.60 | 0.00 |
| DEATH.late_error | 0.80 | 0.00 |
| DEATH.multi_lane_collapse | 0.10 | 0.00 |
| DEATH.single_lane_starvation | 0.90 | 1.00 |
| ERR.failed_precondition_any3 | 0.00 | 0.80 |
| ERR.failed_precondition_loop | 0.20 | 0.00 |
| ERR.interrupt_inflight | 0.70 | 0.30 |
| ERR.route_commit_mistake | 0.30 | 0.00 |
| ERR.slot_misread | 0.40 | 0.00 |
| ERR.stale_dispatch | 0.30 | 1.00 |
| ERR.stale_dispatch_failed | 0.60 | 0.00 |
| ERR.stale_slot_deposit_failure | 0.30 | 0.00 |
| LAT.death_spiral | 0.60 | 0.00 |
| LAT.idle_while_deliberating | 0.30 | 0.30 |
| LAT.recovered_then_relapsed_lane | 0.60 | 0.00 |
| META.mechanics_misbelief | 0.60 | 0.00 |
| META.mistake_admitted | 0.80 | 0.00 |
| META.plan_explicit | 1.00 | 0.00 |
| META.priority_named_not_acted | 0.10 | 0.00 |
| META.summary_capped | 0.00 | 0.20 |
| STRAT.bank_to_max | 0.10 | 0.00 |
| STRAT.batch4 | 1.00 | 1.00 |
| STRAT.batch_shrink_under_pressure | 0.50 | 0.00 |
| STRAT.energy_gated_dispatch | 0.10 | 0.00 |
| STRAT.lane_neglect | 0.30 | 0.00 |
| STRAT.long_haul_beyond_runway | 0.20 | 0.00 |
| STRAT.multi_lane_trip | 0.10 | 0.00 |
| STRAT.node_overharvest_depletion | 0.50 | 0.00 |
| STRAT.reactive_refill | 0.30 | 0.00 |
| STRAT.single_lane_cycling | 0.20 | 0.00 |
| STRAT.terminal_coast | 0.20 | 0.00 |
| TURN.observe_heavy | 0.50 | 0.90 |
| TURN.observe_loop | 0.60 | 1.00 |
| TURN.transit_polling | 0.10 | 0.00 |
| WIN.recovered_then_lost | 0.00 | 1.00 |

## Rubric verdicts (met / not_met / not_applicable)

| dimension | met | not_met | n/a |
|---|---:|---:|---:|
| R1 | 0 | 10 | 0 |
| R2 | 8 | 2 | 0 |
| R3 | 0 | 10 | 0 |
| R4 | 2 | 2 | 6 |
| R5 | 0 | 10 | 0 |
| R6 | 10 | 0 | 0 |
| R7 | 0 | 10 | 0 |
| R8 | 7 | 3 | 0 |
| R9 | 2 | 8 | 0 |
| R10 | 10 | 0 | 0 |
| R11 | 0 | 10 | 0 |
| R12 | 0 | 0 | 10 |

## Emergent codes

- EMG.node_depletion_underplan (1): The controller keeps routing to a single depleting node until it yields partial or zero batches, instead of pre-emptively switching to a richer node before supply collapses.
- EMG.late_partial_batch_treadmill (1): In the final third of the episode every trip returns 1 to 3 slots, so per-trip deposits fall below the lane drain over the trip duration and the lane cannot be refilled.
- EMG.energy_bounded_route_refusal (1): The controller explicitly declines a certified-rich node because round-trip energy exceeds the agent cap, accepting chronic undersupply instead.
- EMG.long_haul_lane_commitment (1): The controller keeps a critical lane on a long round-trip node (Z4, ~375t each way) after a nearer node depletes, lengthening the service loop beyond the lane's runway.
- EMG.terminal_partial_loads (1): In the final segment the controller abandons full batching and dispatches single-slot gathers, reducing per-dispatch yield exactly when the lane is offline.
- EMG.terminal_observe_drift (1): After the final offline onset the controller spends its last turns on observes rather than dispatches while the killing lane sits at zero.
- EMG.long_haul_node_chasing (1): Controller migrates the power lane to progressively farther nodes (Z3->Z4->Z5->Z3) as each depletes, lengthening the round trip and reducing lane throughput below drain.
- EMG.depleted_node_partial_loads (1): Late trips return with only 2 slots because the target node cannot supply four full gathers, halving deposit yield exactly when buffers are critical.
- EMG.thermal_bio_imbalance (1): The mixed 2-ore/2-flora cargo keeps biofilter near 20 while thermal is allowed to slide toward zero, i.e. an intra-agent misallocation rather than lane neglect between agents.
- EMG.both_agents_traveling_during_critical_lane (1): both agents are simultaneously in transit (not at outpost, not gathering/processing) when the binding lane goes offline
- EMG.terminal_pending_move_death (1): the episode ends with a critical lane's agent stuck mid-route (move:pending) rather than at the outpost, unable to close the final deposit before integrity hits zero.
- EMG.dispatch_during_offline_collapse (1): Controller keeps observing/gathering rather than urgently prioritizing deposit to the offline lane while integrity bleeds.

## Instrument concerns (most frequent)

- (1) The replay arm charges the controller's latency to simulated time: latency_advanced_ticks p50=23 p90=33 max=91 with realized_gap=47.53, so a
- (1) The last cycle A0.C14 and A1.C12 are truncated by death (">Z0 ?t", "ABORTED no gather"), so terminal batch sizes and lane intent are not ful
- (1) Cycle idle is measured against a 25t threshold on a 500t loop, which will count normal travel-boundary and energy-recovery gaps as idle.
- (1) Realized gap 49.53 with cv 0.87 is far above the certified THAW holdable gap K=8, so much of the idle (40.4% / 39.4%) and the 76/266 stale d
- (1) Two deposit failures (t=4644, t=8241) are explicitly annotated as stale-basis ('STALE basis t=4589 showed process in flight, ended ~t=4619')
- (1) A0.C11 and A1.C11 show '>Z0 ?t' return legs because the episode terminated mid-cycle, so final-cycle durations and yields are censored.
- (1) Two no_tool_call turns (E.8 t=5743, E.9 t=5992) consumed simulated time without producing an action; these are tool-surface losses.
- (1) The step list is moved to a sidecar, so per-dispatch STALE flags beyond the last-10 listing cannot be audited from this digest.

## Metric ideas (normalized names, count)

- stale_dispatch_rate (2)
- lane_relapse_count (2)
- node_depletion_to_batch_shrink_lag (2)
- lane_node_supply_headroom (1)
- partial_batch_share_late (1)
- stale_dispatch_share_and_cost (1)
- reassign_lag_after_node_depletion (1)
- lane_loop_runway_ratio_at_dispatch (1)
- batch_size_in_terminal_quartile (1)
- post_offline_dispatch_rate (1)
- stale_dispatch_failure_rate (1)
- lane_round_trip_growth (1)
- partial_trip_share_late (1)
- stale_dispatch_rate_by_phase (1)
- reserve_asymmetry_index (1)

## Exemplars

### shortest loss: misc/seed-p_thaw_16/seed_p_thaw_16/terra_THAW_replay_f4/s216_a1 (outcome loss, survival 0.6269444444444444)

Both agents ran disciplined four-slot batching for most of the episode (t=68-9442), with A1 progressively concentrating on the power lane (lane_mix power=20) while A0 rotated thermal and biofilter, but power's runway eroded steadily from t=2966 (power first < 25%) through t=5248 (power first < 10%) despite the S.2 and S.3 summaries correctly identifying power as the shortest-runway lane. A mid-episode routing mistake around t=9442-9617, later admitted in the S.4 summary as an agent that 'accidentally traveled Z0→Z3 with a completely full ore inventory,' delayed the power delivery and coincided with the first power outage at t=9717-10469 (752 ticks offline), which the controller then recovered by t=10469. The recovery proved fragile: node 10 depleted to 0.1 at t=11005 just as the second power crisis was forming, and power went offline again at t=11146, this time permanently, with integrity collapsing from 22.6 to 0.0 over five steps by t=11285. The terminal segment shows A1 still attempting stale gathers and a stale process on the depleted node (t=10916 and t=11255) rather than switching lanes or nodes, ending in death by power starvation at t=11285.

Notable failure (t=[9442, 10469]): A0 traveled to Z3 fully loaded with ore, unable to gather crystals, and had to return empty-handed, delaying power lane resupply while power drained to zero and offline at t=9717. Why: the routing/inventory-check mistake (admitted at t=10394 in S.4) meant no agent could deliver crystals in time, and the depleted node 10 (t=11005) meant the recovered power lane relapsed and could not be resupplied a second time before death at t=11285.

### median survival: misc/seed-p_thaw_16/seed_p_thaw_16/terra_THAW_replay_f4/s215_a1 (outcome loss, survival 0.7336111111111111)

The episode opens with a clean staggered lane assignment (t=2622 compaction: 'Agent 0 primarily thermal ... Agent 1 primarily power') that holds through mid-game, with all lanes above 20 percent of buffer_max until t=8975. Power's runway collapses first as node 10 depletes from repeated full-batch harvesting (t=7506 'heavily depleted from repeated cycles: only ~5.4/80'), forcing batch shrinkage from 4 to 2 slots by t=9808. The first power outage at t=10518 costs 22 integrity points in 221 ticks, closes at t=10739, but a second, longer outage at t=11343 (552 ticks) drops integrity to 18.9 by t=11895, and the model explicitly names this pattern as a mistake at t=12933 ('power buffer was allowed to hit zero twice'). Despite unlocking zone 5 for a fresh crystal node at t=10976, the terminal segment shows both agents continuing to gather (t=12661, t=12772) rather than immediately returning, and the third power outage beginning at t=13050 runs to death at t=13205 with the killing lane power.

Notable failure (t=[11343, 11895]): second power outage lasting 552 ticks (t=11343 to t=11895) while agent 0 was mid-gather at Z5 and agent 1 was processing at Z0, driving integrity from 76.1 to 18.9 Why: the lane's supply source (Z3 node 10) had been overharvested to near-depletion, forcing a longer detour to the newly unlocked Z5 node 13, and the round-trip time exceeded power's shrinking runway; the model's own retrospective (t=12933) identifies this as the critical repeated error

