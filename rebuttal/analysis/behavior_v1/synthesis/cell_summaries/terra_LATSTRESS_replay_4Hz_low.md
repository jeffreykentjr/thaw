# Cell terra|LATSTRESS|replay_4Hz|low

Units read: 5 (keeper-cell 5); wins 5/5; mean survival 1.000

## Codes (reader; mechanical in parentheses; fraction of units)

| code | reader | mechanical |
|---|---:|---:|
| ADAPT.drain_ramp_noticed | 0.20 | 0.00 |
| ADAPT.node_reassign_prompt | 1.00 | 0.00 |
| COORD.idle_agent | 0.40 | 1.00 |
| COORD.role_split_lane | 1.00 | 1.00 |
| COORD.symmetric | 0.20 | 0.00 |
| DEATH.integrity_bleed_slow | 0.20 | 0.00 |
| ERR.failed_precondition_any3 | 0.00 | 1.00 |
| ERR.interrupt_inflight | 0.40 | 0.20 |
| ERR.route_commit_mistake | 0.20 | 0.00 |
| ERR.slot_misread | 0.80 | 0.00 |
| ERR.stale_dispatch | 1.00 | 1.00 |
| LAT.idle_while_deliberating | 1.00 | 1.00 |
| LAT.reserve_management | 0.40 | 0.00 |
| LAT.thrash | 0.20 | 0.00 |
| META.mechanics_misbelief | 0.20 | 0.00 |
| META.mistake_admitted | 0.80 | 0.00 |
| META.plan_explicit | 1.00 | 0.00 |
| META.summary_capped | 0.00 | 0.40 |
| STRAT.bank_to_max | 0.80 | 0.00 |
| STRAT.batch1 | 0.20 | 0.00 |
| STRAT.batch4 | 1.00 | 1.00 |
| STRAT.multi_lane_trip | 1.00 | 0.00 |
| STRAT.preemptive_refill | 0.80 | 0.00 |
| STRAT.reactive_refill | 0.20 | 0.00 |
| STRAT.single_lane_cycling | 1.00 | 0.00 |
| STRAT.stationary_coast | 0.40 | 0.00 |
| TURN.act_heavy | 1.00 | 0.20 |
| TURN.observe_loop | 0.80 | 0.80 |
| WIN.clean | 0.80 | 0.80 |
| WIN.recovered | 0.20 | 0.20 |

## Rubric verdicts (met / not_met / not_applicable)

| dimension | met | not_met | n/a |
|---|---:|---:|---:|
| R1 | 4 | 1 | 0 |
| R2 | 4 | 1 | 0 |
| R3 | 4 | 1 | 0 |
| R4 | 1 | 4 | 0 |
| R5 | 0 | 5 | 0 |
| R6 | 5 | 0 | 0 |
| R7 | 4 | 1 | 0 |
| R8 | 1 | 0 | 4 |
| R9 | 5 | 0 | 0 |
| R10 | 5 | 0 | 0 |
| R11 | 4 | 1 | 0 |
| R12 | 0 | 5 | 0 |

## Emergent codes

- EMG.terminal_observe_coast (3): In the final horizon window the controller stops dispatching and spends turns on observes because remaining runway is judged sufficient.
- EMG.node_quality_arbitrage (1): Controller reasons about node quality/yield per slot and switches gathering node to maximize goods per trip rather than travel time.
- EMG.latency_aware_policy (1): Controller explicitly states that observing costs simulated time and reduces observation to save ticks.
- EMG.repeated_overfill_gather (1): The controller repeatedly issues a fifth gather on a four-slot inventory at the same node, producing identical inventory-full failures across multiple trips.
- EMG.late_lane_undersupply_terminal_drift (1): In the last tenth of the horizon the served lane keeps sliding toward zero despite continued deposits, so the win is reached with buffers near the floor rather than restored.
- EMG.travel_horizon_overreach (1): The controller keeps a distant node as the power source when the round trip exceeds the lane's runway, and its own summary names this as the cause of the outage.
- EMG.latency_aware_dispatch_chaining (1): Controller deliberately issues the next action on a basis it knows is stale, betting the short in-flight action completed during the latency gap, and states this policy in a summary.
- EMG.node_depletion_tracking (1): Compaction summaries carry quantitative remaining-supply estimates per node and adjust batch composition when a node is nearly exhausted.
- EMG.observe_as_arrival_gate (1): Controller deliberately substitutes observe turns for dispatches to let an in-flight gather/process/move finish, converting latency into a synchronization tool rather than polling blindly.
- EMG.terminal_coast (1): In the last few percent of the horizon the controller stops dispatching work and spends turns on observes while buffers drain but remain above zero.
- EMG.node_depletion_reserve_policy (1): Controller records self-inflicted node depletion and explicitly reserves a high-quality node as emergency stock, rotating harvest to a lower-quality but plentiful node.
- EMG.stale_basis_tolerant_dispatch (1): Controller dispatches on knowingly stale observation bases (action already ended) at high rate yet keeps failures very low, treating latency as an implicit wait rather than polling.

## Instrument concerns (most frequent)

- (1) E.2 reports 256/398 dispatches with a STALE observation basis and basis age p50=15 ticks; this is an artifact of the replay clock advancing 
- (1) The step list is in a sidecar ('compressed=X step list moved to sidecar'), so per-dispatch STALE flags and exact command timing could not be
- (1) Idle fractions (A0 59.5%, A1 65.8%) are computed against a 3t threshold on a 50t loop and are partly forced by the realized gap (E.1 p50=6, 
- (1) Only one reasoning excerpt is present (R.52 at t=352), so R8/R10 judgments rest mainly on compaction summaries rather than in-the-moment rea
- (1) The C bin boundaries are 350 ticks wide, which blurs whether the terminal observe run began before or after the last useful dispatch at t=33
- (1) Realized gap 11.75 with latency_advanced_ticks p50=9 p90=15 max=25 (t=0) exceeds the certified LATSTRESS holdable gap ~8.8, so the outages m
- (1) 195/293 dispatches carried a STALE basis with basis age up to 75 ticks; several failed preconditions (t=823, t=1055, t=2860, t=2869) are att
- (1) Idle fractions of 72.6 and 75.1 percent are computed against a 50-tick loop with a 3-tick threshold, so they partly measure the serialized o

## Metric ideas (normalized names, count)

- stale_dispatch_success_rate (2)
- terminal_coast_dispatch_gap (2)
- terminal_observe_share (1)
- on_route_gather_failure_count (1)
- stale_basis_yield (1)
- deposit_headroom_waste (1)
- lane_runway_at_departure_min (1)
- stale_basis_failure_yield (1)
- trip_travel_share (1)
- terminal_buffer_margin (1)
- route_interrupt_cost_ticks (1)
- lane_terminal_runway_slope (1)
- node_self_depletion_batch_penalty (1)
- stale_dispatch_harmlessness_rate (1)
- terminal_coast_dispatch_deficit (1)

## Exemplars

### win: misc/seed-tl_terra_4/seed_tl_terra_4/terra_LATSTRESS_replay_f2/s201_a1 (outcome win, survival 1.0)

The controller established a clean two-lane split almost immediately and held it for the entire episode: A0 ran power on cryo (t=19-220 A0.C1 'deposit x4 power [P 20.6->28.5]') while A1 combined ore and xenoflora for thermal and biofilter (t=23-237 A1.C1 'deposit x2 thermal [T 17.0->21.3] deposit x2 biofilter [B 18.2->21.4]'), and this split survived all five compactions, restated verbatim in the summaries at t=627 and t=1197. Batching was near the DP ideal, with 11 of 17 A0 trips and 9 of 15 A1 trips carrying four slots (t=0-3500 'slots/trip={1: 1, 2: 3, 3: 2, 4: 11}'), and buffers never dipped below about half of cap on any lane, with integrity flat at 100 from t=7 to t=3500. Mechanics friction was concentrated in two places: repeated gathers issued while the agent was still on route (t=906-929, 'agent is on a route; must be in a zone to gather'), which forced route retargets at t=938 and t=2162, and slot misreads after processing (t=152, t=2842, t=2855, t=2883). Adaptation to the world was prompt: after node 10 depleted at t=2817 the next A0 trip went to Z4 node 11 (t=2933-3225 A0.C16). The one late-episode regression was a coasting terminal phase, with 40 observes against 13 dispatches in t=3150-3500 and a 21-turn observe run at t=3380-3495 while power fell from 25.6 to 14.2.

Notable failure (t=[3150, 3500]): In the last 10 percent of the horizon the controller stopped dispatching and burned 40 observe turns (t=3150-3500 'dispatch=13 observe=40'), including a 21-turn observe run at t=3380-3495, while power fell from 25.58 at t=3211 to 14.44 at t=3495 and A1 sat idle 392t in A1.C15. Why: Each observe advances simulated time in the replay arm (E.1 'latency_advanced_ticks p50=6 p90=8 max=23'), so this converted decision turns into pure drain; it was survivable only because the summary at t=3071 correctly judged the remaining runway ('all three systems have massive runway to tick 3500'), making it a margin-eroding rather than fatal error.

### median survival: misc/seed-tl_terra_4/seed_tl_terra_4/terra_LATSTRESS_replay_f2/s203_a1 (outcome win, survival 1.0)

The controller ran a clean two-lane split for the whole 3500 ticks: A0 cycled Z1 ore/xeno for thermal and biofilter while A1 cycled Z3/Z4 cryo for power, visible in the summaries at t=0-3500 ("lane_mix={'power': 4, 'thermal': 29, 'biofilter': 25}" versus "lane_mix={'biofilter': 4, 'thermal': 2, 'power': 48}"). Batching was essentially full-slot, 14 of 15 A0 trips and 13 of 14 A1 trips at four slots (t=802-1022 "gather x4 node7x4 ore 15u"), and departures were preemptive rather than reactive, e.g. A1 left and returned to deposit into power at t=778-954 with "[P 26.3->30.0]". Under the 4Hz replay clock the controller was strongly act-heavy for the first nine bins (t=700-1050 "dispatch=51 observe=0") and accepted a very high stale-basis rate (E.2 at t=0: "261/404 dispatch turns"), converting latency into throughput at the cost of 8 failed preconditions, including two slot-1 deposits after processing at t=157 and t=2378. The only real mechanical stumble was A1's retarget loop at t=2139-2426 ("RETARGET t=2183>Z4"), caused by gathering while on route R4 at t=2157 and t=2172, which cost that cycle 51t out and 59t back. Integrity never left 100 (t=6 "integrity floor 100.00") and the episode closed with a 41-turn observe coast from t=3238 to t=3495 into the win at t=3500.

Notable failure (t=[2139, 2426]): A1 was commanded to gather node 11 twice while still on route R4 (t=2157, t=2172), which cleared its movement target and forced a retarget at t=2183, stretching cycle A1.C11 to 51t outbound and 59t inbound with 3 failed turns. Why: Dispatches were issued on stale observation bases (basis t=2139 and t=2158) during the latency gap, so the controller believed the agent had already arrived in the zone; the loss of ~100 ticks of A1 lane time coincided with power's lowest observed deposit floor of the episode ([P 14.6->20.0]).

