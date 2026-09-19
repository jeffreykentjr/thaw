# Cell terra|LATSTRESS|injected|low

Units read: 27 (keeper-cell 27); wins 8/27; mean survival 0.698

## Codes (reader; mechanical in parentheses; fraction of units)

| code | reader | mechanical |
|---|---:|---:|
| ADAPT.accepted_offline_tradeoff | 0.07 | 0.00 |
| ADAPT.node_reassign_prompt | 0.30 | 0.00 |
| COORD.idle_agent | 0.30 | 1.00 |
| COORD.role_split_lane | 0.89 | 0.63 |
| COORD.second_agent_not_reassigned | 0.07 | 0.00 |
| COORD.symmetric | 0.11 | 0.00 |
| DEATH.integrity_bleed_slow | 0.67 | 0.00 |
| DEATH.late_error | 0.44 | 0.00 |
| DEATH.multi_lane_collapse | 0.56 | 0.41 |
| DEATH.single_lane_starvation | 0.22 | 0.30 |
| ERR.energy_stall | 0.04 | 0.04 |
| ERR.failed_precondition_any3 | 0.00 | 0.63 |
| ERR.failed_precondition_loop | 0.04 | 0.00 |
| ERR.interrupt_inflight | 0.26 | 0.30 |
| ERR.route_commit_mistake | 0.22 | 0.00 |
| ERR.slot_misread | 0.48 | 0.00 |
| ERR.stale_dispatch | 0.48 | 1.00 |
| ERR.stale_dispatch_failed | 0.56 | 0.00 |
| ERR.stale_slot_deposit_failure | 0.04 | 0.00 |
| LAT.command_starvation | 0.15 | 0.00 |
| LAT.death_spiral | 0.56 | 0.00 |
| LAT.deposit_dribble_below_drain | 0.04 | 0.00 |
| LAT.idle_while_deliberating | 0.48 | 1.00 |
| LAT.per_slot_serialization | 0.22 | 0.00 |
| LAT.recovered_then_relapsed_lane | 0.52 | 0.00 |
| LAT.reserve_management | 0.11 | 0.00 |
| LAT.thrash | 0.07 | 0.00 |
| META.mechanics_misbelief | 0.30 | 0.00 |
| META.mistake_admitted | 0.56 | 0.00 |
| META.plan_explicit | 0.59 | 0.00 |
| META.priority_named_not_acted | 0.07 | 0.00 |
| META.summary_capped | 0.00 | 0.11 |
| STRAT.bank_to_max | 0.26 | 0.00 |
| STRAT.batch1 | 0.37 | 0.52 |
| STRAT.batch2 | 0.04 | 0.04 |
| STRAT.batch4 | 0.78 | 0.44 |
| STRAT.batch_shrink_under_pressure | 0.44 | 0.00 |
| STRAT.lane_neglect | 0.33 | 0.00 |
| STRAT.long_haul_beyond_runway | 0.04 | 0.00 |
| STRAT.multi_lane_trip | 0.33 | 0.00 |
| STRAT.node_overharvest_depletion | 0.15 | 0.00 |
| STRAT.preemptive_refill | 0.26 | 0.00 |
| STRAT.reactive_refill | 0.30 | 0.00 |
| STRAT.single_lane_cycling | 0.44 | 0.00 |
| STRAT.stationary_coast | 0.26 | 0.00 |
| STRAT.terminal_coast | 0.04 | 0.00 |
| TURN.act_heavy | 0.52 | 0.48 |
| TURN.get_rules_as_clock | 0.07 | 0.00 |
| TURN.observe_heavy | 0.19 | 0.07 |
| TURN.observe_loop | 0.26 | 0.26 |
| TURN.polling_inflight | 0.15 | 0.00 |
| WIN.clean | 0.26 | 0.26 |
| WIN.recovered | 0.04 | 0.04 |
| WIN.recovered_then_lost | 0.00 | 0.67 |

## Rubric verdicts (met / not_met / not_applicable)

| dimension | met | not_met | n/a |
|---|---:|---:|---:|
| R1 | 5 | 22 | 0 |
| R2 | 11 | 17 | 0 |
| R3 | 2 | 25 | 0 |
| R4 | 7 | 5 | 15 |
| R5 | 2 | 25 | 0 |
| R6 | 27 | 0 | 0 |
| R7 | 3 | 24 | 0 |
| R8 | 2 | 0 | 25 |
| R9 | 11 | 16 | 0 |
| R10 | 13 | 4 | 10 |
| R11 | 7 | 20 | 0 |
| R12 | 0 | 27 | 0 |

## Emergent codes

- EMG.arrival_bet_dispatch (2): Controller issues gather/process against a basis that still shows the agent en route, betting the arrival will complete before the command lands.
- EMG.pipelined_single_slot_dispatch (1): The controller issues one gather/process/deposit per turn for each slot rather than batching multi-slot work, so a four-slot round trip consumes a dozen or more latency-charged turns.
- EMG.terminal_deposit_after_offline (1): Deposits continue into a lane after all lanes read zero and integrity is already bleeding, so the goods arrive too late to reopen any lane.
- EMG.serial_single_slot_processing (1): A four-slot gather is converted into goods one slot at a time with a full controller turn (and its latency cost) per process and per deposit, so one trip's yield is spread over hundreds of ticks.
- EMG.drip_deposit_at_zero (1): Deposits arrive only after the lane buffer has already hit 0.00, restoring roughly one unit-batch (about 2.96) that drains away before the next deposit, producing repeated short offline intervals.
- EMG.batch_decay_under_gap (1): Trip batch size falls from full slots early to single slots later in the episode as the realized decision gap consumes the time needed for multi-gather trips.
- EMG.one_dispatch_per_agent_serialization (1): Each agent receives at most one command per controller turn, so per-agent command cadence equals roughly twice the realized gap and the agent idles between micro-steps even though a whole trip was planned.
- EMG.high_stale_dispatch_rate (1): a large share of dispatches (near or above half of decisions) carry a STALE basis flag even when they succeed, indicating chronic clock/observation lag under injected latency.
- EMG.deep_idle_between_dispatches (1): an agent accumulates large fractions of survival time idle between successive dispatches despite a low observe count, indicating the latency clock rather than deliberation drives idle time.
- EMG.high_stale_basis_rate (1): A large fraction of dispatch turns proceed on an observation basis already invalidated by elapsed latency, without necessarily failing.
- EMG.thermal_lane_neglect_under_stale_load (1): The thermal lane received zero deposits after the initial cycle while both agents' late dispatches went stale, leaving thermal to drain to zero and stay offline to death.
- EMG.stale_basis_saturation (1): a very high fraction of dispatch turns are STALE-flagged due to compressed clock/latency creating basis lag, without necessarily failing.

## Instrument concerns (most frequent)

- (1) In the injected arm every turn advances the world by the model's latency; realized_gap=28.20 against loop~50t means the harness clock, not t
- (1) 34 of 50 dispatches carried a STALE basis with age p50=60, so most commands were issued against an observation the harness had already inval
- (1) One step advanced 73 ticks (t=918 deposit +73t), a single outlier turn worth 1.5 loops, indicating latency variance (cv=0.39) that the contr
- (1) The digest reports 48 dispatch turns in H but E.2 counts 34/50 dispatch turns; the denominator difference (dispatch vs dispatch incl. failed
- (1) Injected 16.0Hz latency with realized_gap=35.32 (cv=0.48) against loop~50t means the harness itself consumes most of the loop slack; the 80.
- (1) 13/35 STALE dispatches with basis age p50=53 max=118 mean many commands were issued against observations the harness had already invalidated
- (1) The A0.C1 and A1.C1 cycle rows span nearly the whole episode (t=153-1143, t=179-1162) because per-slot processing is folded into one 'cycle'
- (1) The first turn's latency was anomalously large (t=125 A1 observe() -> ok +99t), consuming ~7% of survival before any dispatch.

## Metric ideas (normalized names, count)

- offline_recurrence_count (4)
- stale_basis_failure_rate (4)
- lane_relapse_count (3)
- stale_basis_dispatch_rate (3)
- stale_basis_dispatch_share (3)
- terminal_coast_observe_share (3)
- stale_dispatch_failure_rate (2)
- offline_interval_recurrence_count (2)
- dispatch_turns_per_slot_delivered (1)
- cycle_duration_over_nominal_loop (1)
- deposits_after_all_lanes_zero (1)
- stale_basis_age_at_failure (1)
- turns_per_delivered_unit (1)
- deposit_at_zero_share (1)
- stale_dispatch_age_p95 (1)

## Exemplars

### win: misc/seed-p_terra_inj2/seed_p_terra_inj2/terra_LATSTRESS_injected/s201_a1 (outcome win, survival 1.0)

The controller established a clean lane split almost immediately, with A0 running Z1 ore/xeno for thermal and biofilter and A1 running cryo for power, a division restated in every compaction (t=2448 "A0 handles Z1 ore/xeno for thermal/bio; A1 handles Z4 crystal for power"), and it held that split across all eleven compactions without losing ownership. Batching was strong early (t=10 "gather x4 node10x4 cryo 15u") but degraded to one- and two-slot trips in the mid-episode as nodes depleted (t=781 "gather x1 node8 xeno", t=2517 "node 7 (ore, Z1) depleted to 0.0"), and A1 reassigned to Z4 within one loop after Z3 emptied at t=923 (t=1000 "A1.C9 Z0>Z4 10t | gather x4 node11x4 cryo 20u"). Buffers never came near danger: the milestone line at t=1749 shows "T=27.9/30 P=24.3/30 B=28.9/30 I=100.0", and the integrity floor stayed at 100.00 from t=3 to the win at t=3500. The cost of safety was turn economy: observe turns equalled dispatches over the episode (t=0 "observe=463"), 139 of 469 dispatches carried a stale basis (t=0 "STALE-basis dispatches: 139/469 dispatch turns"), and both agents idled about half the run (t=0 "idle=2014t (57.5% of survival"). From t=3112 the controller deliberately coasted, aborting A1's last trip (t=3112 "ABORTED no gather") and then burning 44 consecutive observes (t=3364 "longest consecutive observe run: 44 turns, 135 ticks") on an explicit runway projection (t=3359 "projected end buffers roughly thermal 14.5, power 19.4, bio 28.2").

Notable failure (t=[1459, 1464]): A0's move_to was interrupted at t=1459 ("A0 move_to(target_zone=0) -> interrupted [action changed]") and the follow-up gather then failed because the agent was on a route (t=1464 "failed_precondition [agent is on a route; must be in a zone to gather]"), leaving A0.C12 with "process x1" and "idle 144t in 6 spans". Why: Under injected latency the controller's basis was already several ticks old ("basis t=1460"), so it dispatched into a transit state it believed had ended; the harness treats a non-move command on a route as both a failure and a movement halt, converting one stale read into a lost load and a long stall.

### shortest loss: misc/seed-p_terra_inj16b/seed_p_terra_inj16b/terra_LATSTRESS_injected/s208_a1 (outcome loss, survival 0.34685714285714286)

Both agents ran full four-slot batches early (t=75-849 for A0 on power/thermal-adjacent cryo, t=93-1006 for A1 on thermal/biofilter), consistent with role-split lanes, but the controller's latency-priced dispatches meant 29 of 41 dispatch turns operated on stale observation bases (t=0, E.2). Power crossed below 25% by t=447 and below 10% by t=871, then went fully offline at t=953 while A0 was still departing to gather at Z3 and A1 was mid-process at Z0 (t=953, E.6), showing no reassignment of either agent toward the collapsing lane. Thermal followed it offline at t=1085 while A0 was again gathering at Z3 and A1 gathering at Z1 (t=1085, E.8), producing a multi-lane collapse. Integrity bled from 100 to 0 over the span t=953-1214 (E.5) with no recovery, and the terminal segment (t=849-1214) shows a chain of STALE-flagged dispatches (ages 39-94 ticks) continuing to gather and process even as both critical lanes sat at zero, ending in death at t=1214 with thermal and power both offline (E.10).

Notable failure (t=[953, 1214]): Power buffer hit zero at t=953 while both agents were engaged in unrelated actions (A0 gathering at Z3, A1 processing at Z0), and thermal followed at t=1085 with agents still on gather trips rather than being redirected to shore up either drained lane. Why: The controller kept dispatching pre-planned lane cycles (power via A0, thermal/biofilter via A1) without adapting to the widening runway gap; combined with a 29/41 stale-basis dispatch rate (E.2), commands were issued against outdated buffer states, so neither agent's trajectory changed as power and then thermal crossed to zero, producing the multi-lane collapse that killed the run.

### median survival: misc/seed-p_terra_inj8/seed_p_terra_inj8/terra_LATSTRESS_injected/s202_a1 (outcome loss, survival 0.6991428571428572)

The controller ran an almost purely act-heavy loop on LATSTRESS at 8.0Hz with realized gap 13.86, spending only 3 observe turns across 174 decisions (t=0 header), and both agents opened with clean four-slot trips (A0.C1 t=77-507, A1.C1 t=91-405). Power was already the binding lane and slid steadily: it crossed 25 percent at t=911 and 10 percent at t=1176, and from A0.C5 onward the controller abandoned batching to run single-slot cryo sprints that each returned only about 3 units (t=1419-1555 'deposit x1 power [P 0.0->3.0]'), a cadence that could not match the 0.03936 drain over ~120t cycles. Power went offline four times (t=1480, t=1767, t=2156, t=2320) and integrity bled from 100 at t=1480 to 0 at t=2447, with thermal joining the collapse at t=2340. The clock did the rest of the damage: 120 of 171 dispatches were STALE-basis (t=0 E.2) and both agents were idle about 75 percent of survival (A0 idle=1825t, A1 idle=1839t), so slot-empty deposit failures recurred right into the terminal segment at t=2420. Compaction summaries at t=1176 and t=2287 preserved explicit lane roles and even diagnosed the on-route interruption bug, so memory continuity was good; the failure was economic, not amnesic.

Notable failure (t=[1301, 2263]): From A0.C5 (t=1301) through A0.C9 (t=2069-2263) the controller answered the power emergency with repeated single-slot cryo trips yielding 'deposit x1 power [P 0.0->3.0]', instead of a full four-slot crystal run that would have banked enough FuelRod to break the outage cycle. Why: Each single-slot round trip cost roughly 120-190 ticks of wall time (A0.C9 t=2069-2263) while delivering ~3 units against a 0.03936/tick drain, so power re-hit zero at t=1767, t=2156 and t=2320; per-dispatch yield n/(2+3n) rises with n, and under a 13.86 realized gap the small batches multiplied the number of latency-costing turns per delivered unit.

