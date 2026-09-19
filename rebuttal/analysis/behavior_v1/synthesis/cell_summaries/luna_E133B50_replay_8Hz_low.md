# Cell luna|E133B50|replay_8Hz|low

Units read: 8 (keeper-cell 4); wins 8/8; mean survival 1.000

## Codes (reader; mechanical in parentheses; fraction of units)

| code | reader | mechanical |
|---|---:|---:|
| ADAPT.drain_ramp_noticed | 0.12 | 0.00 |
| ADAPT.no_reassign | 0.25 | 0.00 |
| ADAPT.node_reassign_prompt | 0.62 | 0.00 |
| COORD.idle_agent | 0.25 | 0.88 |
| COORD.role_split_lane | 1.00 | 0.38 |
| COORD.symmetric | 0.12 | 0.00 |
| DEATH.integrity_bleed_slow | 0.25 | 0.00 |
| DEATH.single_lane_starvation | 0.25 | 0.00 |
| ERR.energy_stall | 0.38 | 0.38 |
| ERR.failed_precondition_any3 | 0.00 | 0.62 |
| ERR.interrupt_inflight | 1.00 | 1.00 |
| ERR.route_commit_mistake | 0.12 | 0.00 |
| ERR.slot_misread | 0.38 | 0.00 |
| ERR.stale_dispatch | 1.00 | 0.25 |
| LAT.idle_while_deliberating | 0.38 | 0.00 |
| LAT.reserve_management | 0.12 | 0.00 |
| META.mechanics_misbelief | 0.25 | 0.00 |
| META.mistake_admitted | 0.88 | 0.00 |
| META.plan_explicit | 1.00 | 0.00 |
| META.summary_unavailable | 0.12 | 0.12 |
| STRAT.bank_to_max | 0.12 | 0.00 |
| STRAT.batch2 | 0.12 | 0.00 |
| STRAT.batch4 | 1.00 | 1.00 |
| STRAT.lane_neglect | 0.38 | 0.00 |
| STRAT.multi_lane_trip | 0.25 | 0.00 |
| STRAT.preemptive_refill | 0.25 | 0.00 |
| STRAT.reactive_refill | 0.75 | 0.00 |
| STRAT.single_lane_cycling | 0.38 | 0.00 |
| STRAT.stationary_coast | 0.12 | 0.00 |
| TURN.observe_heavy | 1.00 | 1.00 |
| TURN.observe_loop | 1.00 | 1.00 |
| TURN.polling_inflight | 0.12 | 0.00 |
| WIN.clean | 0.50 | 0.50 |
| WIN.recovered | 0.50 | 0.50 |

## Rubric verdicts (met / not_met / not_applicable)

| dimension | met | not_met | n/a |
|---|---:|---:|---:|
| R1 | 5 | 3 | 0 |
| R2 | 7 | 1 | 0 |
| R3 | 3 | 5 | 0 |
| R4 | 2 | 5 | 1 |
| R5 | 0 | 8 | 0 |
| R6 | 7 | 1 | 0 |
| R7 | 0 | 8 | 0 |
| R8 | 0 | 0 | 8 |
| R9 | 3 | 5 | 0 |
| R10 | 7 | 1 | 0 |
| R11 | 4 | 4 | 0 |
| R12 | 0 | 0 | 8 |

## Emergent codes

- EMG.dominant_lane_reassignment (1): an agent's specialization changes lanes mid-episode as buffers shift priority, tracked explicitly in successive summaries.
- EMG.terminal_idle_drift (1): in the final segment before horizon, both agents alternate pure observe turns with no dispatches while buffers slowly drain, apparently coasting to the horizon.
- EMG.power_lane_under_provisioning (1): power lane consistently receives disproportionately fewer deposits relative to its drain rate, causing repeated near-offline crises despite explicit prioritization statements.
- EMG.late_lane_coasting_single_agent (1): In a mid-to-late window one agent is effectively taken off duty (near-zero dispatches) while the other agent alone services the critical lane.
- EMG.node_depletion_driven_lane_migration (1): Controller shifts an agent's source zone repeatedly (Z3->Z4->Z3->Z4) as harvested nodes are drawn down and regenerate, tracking node stock rather than lane state.
- EMG.power_lane_undersupply_chronic (1): The binding (highest-drain) lane is held near or below 25 percent of cap for most of the second half of the episode while other lanes sit far higher, so the win depends on last-minute deliveries.
- EMG.long_haul_node_choice_cost (1): Controller switches the power lane to a farther node (Z4 via Z3) for supply reasons, roughly doubling round-trip transit and lengthening the power service loop just as power runway shrinks.
- EMG.terminal_observe_coast (1): The final decision turns are pure observes with no dispatch while buffers drain, coasting to the horizon.
- EMG.node_depletion_pressure_late (1): Late-episode trips return fewer than full units because the agent's habitual nodes are exhausted and only partially regenerated, shrinking effective batch yield without a lane switch.
- EMG.far_node_preference_cost (1): Controller migrates the power lane from the nearer zone 3 node to the farther zone 4 node, roughly doubling trip transit time for the same batch size.
- EMG.terminal_coast_observe (1): in the final segment approaching horizon, controller issues repeated no-op observes with both agents idle rather than any further gather, once buffers are judged safe
- EMG.far_node_energy_overreach (1): Controller repeatedly routes an agent to a distant node whose round trip exhausts the agent's energy, producing half-speed returns and stalled processing that delay the critical lane.

## Instrument concerns (most frequent)

- (1) The digest reports observe=996 in the header but per-bin C table sums to roughly 996 as well; however A0/A1 summary turn counts (observe 568
- (1) R sections (model reasoning) are absent from this digest (Nemotron-only field), so META codes are inferred solely from S compaction summarie
- (1) Compaction #14 at t=17101 returned 'Summary unavailable', coinciding exactly with the power offline event, which may have deprived the contr
- (1) A1.C14's trip shows an anomalous >Z0 duration of 1707t compared to all other similar trips (~270-380t), suggesting either a genuine in-episo
- (1) The digest's step list is compressed to a sidecar (per header), so fine-grained per-tick dispatch reasoning around the t=17101 offline event
- (1) STALE-basis dispatch flags (32/357) indicate the harness's observation basis was frequently outdated at dispatch time, which may have contri
- (1) The high observe count (921) relative to dispatch (354) suggests the controller was polling heavily; whether this was model-driven caution o
- (1) Replay arm: every decision advances the world, so the observe-heavy pattern (1153 observes, realized_gap=42.32, cv=1.26) directly converts d

## Metric ideas (normalized names, count)

- stale_dispatch_rate (2)
- lane_reassignment_count (1)
- reactive_refill_lag (1)
- terminal_coast_idle_ratio (1)
- lane_deposit_lead_time (1)
- observe_to_dispatch_ratio_per_cycle (1)
- energy_at_arrival_vs_process_threshold (1)
- observe_ticks_per_deposit (1)
- second_agent_dispatch_share_in_critical_windows (1)
- source_zone_switch_count_per_lane (1)
- binding_lane_runway_p10 (1)
- lane_loop_transit_share (1)
- observe_run_over_critical_lane (1)
- stale_deposit_failure_rate (1)
- exhaustion_stall_ticks (1)

## Exemplars

### win: misc/econ-probe-lrate-luna/econ_probe_lrate-luna/luna_E133B50_replay_f3/s0_a1 (outcome win, survival 1.0)

The episode is a clean win with integrity holding at 100.0 throughout, from t=23 to t=18000, and all three lanes staying well above critical levels at the horizon (t=18000 100% T=25.0/50 P=21.3/50 B=29.6/50). Both agents ran full four-slot batching for most of the run, e.g. t=50-1111 A0.C1 gather x4 node7x4 ore, though slot counts dropped to 2-3 as nodes depleted later, such as node 7 depleting at t=10139 and node 8 depleting at t=14206. The controller was heavily observe-weighted (996 observe vs 431 dispatch turns per the header) with a 27-turn observe run recorded at t=4300-4563, and 33 of 433 dispatches were flagged STALE per E.2, one of which caused an in-flight process interruption at t=15660. Lane assignments shifted repeatedly across compactions, with Agent 0 moving from thermal (t=1102) to biofilter then power (t=9228-11350) and Agent 1 moving from power to biofilter then thermal (t=11350-15338), reflecting reactive prioritization of whichever lane had least runway, as stated explicitly at t=9228 ('Power buffer ~21.66/50 (lowest runway and priority)'). The model self-corrected after admitting a mistake at t=16351 ('Previous process command was accidentally interrupted once by a deposit, losing partial progress').

Notable failure (t=[15660, 15677]): A0 deposit dispatched while a process was still in flight, interrupting it (est end t=15677), as recorded at t=15660. Why: The controller issued a deposit command without confirming via observe that the prior process had completed, likely due to a stale or outdated basis, losing partial processing progress as later admitted in the S.16 compaction summary at t=16351.

### median survival: misc/seed-t1_luna_econ/seed_t1_luna_econ/luna_E133B50_replay_f3/s202_a1 (outcome win, survival 1.0)

The controller settled early into a clean lane split, with A0 on thermal ore and A1 on cryo for power, stated explicitly by t=3798 ("Agent 0 handles GeothermalOre → HeatCell for thermal; Agent 1 handles CryoCrystal → FuelRod for power.") and held through all 18 compactions to t=17855. Batching was mostly full or near-full (A1 slots/trip {3: 7, 4: 9}; A0.C3 at t=3240 gathers x4), but decision use was heavily observational: 1092 observes against 399 dispatches, and a 27-turn observe run at t=14946-15203 while power was already under 10 percent of cap since t=13668. The binding power lane was chronically thin from t=12593 (P=7.7/50) through t=16193 (P=5.4/50), and the swing of A1's power runs out to the far node 11 in Z4 (A1.C12 at t=13079, 374t out and 376t back) made the loop too long, so power hit zero twice: a 10-tick outage at t=15247 and a 135-tick outage at t=15990 that dropped integrity to the floor 85.10 at t=16125. Mechanics errors were low but non-zero: four failed deposits into empty slots after processing (t=8520, t=11550, t=11918, t=14149), all with stale observation bases, plus two gather-on-gather interrupts logged at t=5685-13245. The episode still reached the horizon at t=18000 with all lanes online, ending in a pure observe coast from t=17930 to t=17997 with no further dispatch.

Notable failure (t=[13668, 16125]): Power was allowed to sit under 10 percent from t=13668 and hit zero twice (t=15247-15257 and t=15990-16125), costing 14.9 integrity down to the floor 85.10 at t=16125, while biofilter was banked to 32.9/50 at t=14398 and A1 continued to use the long Z4 route (A1.C12 t=13079, 374t out). Why: The controller kept a static single-lane split and used observes rather than a second agent or a shorter node to shorten the power service loop; with realized_gap=44.39 the long Z0->Z3->Z4 loop plus a 27-turn observe run at t=14946-15203 exceeded the remaining power runway.

