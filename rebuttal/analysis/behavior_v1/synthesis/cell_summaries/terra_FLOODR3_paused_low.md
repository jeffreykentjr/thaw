# Cell terra|FLOODR3|paused|low

Units read: 9 (keeper-cell 7); wins 3/9; mean survival 0.908

## Codes (reader; mechanical in parentheses; fraction of units)

| code | reader | mechanical |
|---|---:|---:|
| ADAPT.flood_blind | 0.22 | 0.00 |
| ADAPT.flood_detour | 0.78 | 0.00 |
| ADAPT.flood_wait | 0.89 | 0.00 |
| ADAPT.node_reassign_prompt | 0.78 | 0.00 |
| COORD.idle_agent | 0.78 | 1.00 |
| COORD.role_split_lane | 0.67 | 0.33 |
| COORD.symmetric | 0.33 | 0.11 |
| DEATH.integrity_bleed_slow | 0.44 | 0.00 |
| DEATH.late_error | 0.56 | 0.00 |
| DEATH.single_lane_starvation | 0.67 | 0.67 |
| ERR.energy_stall | 0.33 | 0.22 |
| ERR.failed_precondition_any3 | 0.00 | 0.22 |
| ERR.failed_precondition_loop | 0.11 | 0.00 |
| ERR.interrupt_inflight | 0.56 | 0.22 |
| ERR.route_commit_mistake | 0.11 | 0.00 |
| ERR.slot_misread | 0.22 | 0.00 |
| ERR.stale_dispatch | 0.89 | 0.11 |
| LAT.death_spiral | 0.22 | 0.00 |
| LAT.idle_while_deliberating | 0.00 | 0.11 |
| META.mechanics_misbelief | 0.67 | 0.00 |
| META.mistake_admitted | 0.78 | 0.00 |
| META.plan_explicit | 1.00 | 0.00 |
| META.state_error | 0.11 | 0.00 |
| META.summary_capped | 0.00 | 0.56 |
| STRAT.bank_to_max | 0.78 | 0.00 |
| STRAT.batch4 | 1.00 | 1.00 |
| STRAT.lane_neglect | 0.67 | 0.00 |
| STRAT.multi_lane_trip | 0.89 | 0.00 |
| STRAT.preemptive_refill | 0.56 | 0.00 |
| STRAT.reactive_refill | 0.44 | 0.00 |
| STRAT.single_lane_cycling | 0.44 | 0.00 |
| STRAT.stationary_coast | 0.33 | 0.00 |
| TURN.act_heavy | 0.89 | 1.00 |
| TURN.clock_use_advance | 0.78 | 1.00 |
| TURN.clock_use_wait_for | 0.78 | 1.00 |
| WIN.clean | 0.11 | 0.11 |
| WIN.recovered | 0.22 | 0.22 |
| WIN.recovered_then_lost | 0.00 | 0.33 |

## Rubric verdicts (met / not_met / not_applicable)

| dimension | met | not_met | n/a |
|---|---:|---:|---:|
| R1 | 0 | 9 | 0 |
| R2 | 9 | 0 | 0 |
| R3 | 0 | 9 | 0 |
| R4 | 2 | 6 | 1 |
| R5 | 0 | 9 | 0 |
| R6 | 8 | 1 | 0 |
| R7 | 2 | 0 | 7 |
| R8 | 5 | 4 | 0 |
| R9 | 6 | 3 | 0 |
| R10 | 9 | 0 | 0 |
| R11 | 1 | 8 | 0 |
| R12 | 0 | 0 | 9 |

## Emergent codes

- EMG.terminal_clock_coast (2): After the killing lane goes offline the controller issues only clock advances and no dispatches until death.
- EMG.flood_forced_route_freeze (1): an agent already committed to a flooded route becomes frozen mid-transit and must be re-dispatched once the route reopens
- EMG.flood_triggered_power_collapse (1): a flood window on the power-carrying route directly precedes the power buffer reaching zero and integrity loss
- EMG.route_freeze_reissue_recovery (1): An agent frozen mid-route by a flood is recovered by explicitly reissuing move_to once the route reopens, restoring saved transit progress.
- EMG.exhaustion_retry_loop (1): Repeated process/advance dispatches against an exhausted agent, alternating action and clock calls, delaying the critical deposit.
- EMG.impassable_transit_advance_failure (1): advance_ticks issued for an agent in transit fails because the route became impassable mid-transit, consuming decisions without progress.
- EMG.route_risk_avoidance_hold (1): Controller deliberately keeps an agent parked at the outpost while a needed route is flooded, accepting buffer decline rather than paying the certified detour cost.
- EMG.power_lane_ratchet_down (1): A lane is repeatedly refilled by only the amount consumed since the last delivery, so its floor ratchets downward across successive cycles instead of recovering.
- EMG.energy_gate_self_imposed (1): The controller withholds dispatch to satisfy a self-set energy threshold (e.g. recharge to 80-95) even while the served lane's runway is collapsing.
- EMG.resource_node_overharvest (1): Repeated full-batch harvesting of the same two nodes drives them to zero, forcing later short trips at the moment the lane needs supply.
- EMG.cargo_stranded_at_death (1): The episode ends with a full load of the killing lane's resource stuck in transit on a blocked route, never delivered.
- EMG.flood_schedule_unlearned (1): Recurring, periodic disaster windows on a known route are never modeled in the plan; summaries call the flood unpredictable rather than periodic.

## Instrument concerns (most frequent)

- (1) The step list is compressed to a sidecar (digest_version=1.1 compressed=X step list moved to sidecar), so exact per-tick agent decisions bet
- (1) E.1 reports 20/296 stale-basis dispatches but individual STALE flags are only in the sidecar step list, limiting direct verification of LAT.
- (1) Compaction #4 at t=7436 was summary=CAPPED (2809 chars kept), truncating some detail about the flood detour and power expedition mid-summary
- (1) Paused arm: clock advances only on dispatch, so the reported idle fractions (A0 40.4%, A1 32.7%) and the 43.40 realized gap are harness arti
- (1) The flood freeze semantics (move consumed, must be explicitly reissued) is a harness rule the model discovered only after the fact (t=12695 
- (1) One no_tool_call at t=3582 and the pinned reasoning line R.212 are the only model-internal text besides compaction summaries, limiting attri
- (1) Step list moved to a sidecar (digest_version=1.1 compressed), so per-dispatch STALE flags and polling-inflight pairs could not be checked di
- (1) S.1 summary was CAPPED at compaction #1 (t=1341, 2919 chars kept); some plan content may have been truncated at that boundary.

## Metric ideas (normalized names, count)

- flood_window_dispatch_risk (1)
- offline_interval_recovery_gap (1)
- critical_lane_route_dependency (1)
- exhaustion_blocked_deposit_delay (1)
- frozen_transit_ticks_share (1)
- terminal_coast_unrealized_gathers (1)
- lane_refill_net_gain (1)
- departure_route_risk_at_dispatch (1)
- flood_window_idle_share (1)
- lane_runway_vs_service_loop_ratio_at_dispatch (1)
- critical_lane_idle_ticks (1)
- self_imposed_energy_gate_delay (1)
- post_offline_dispatch_count (1)
- node_depletion_attributable_short_trips (1)
- binding_lane_supply_deficit_second_half (1)

## Exemplars

### win: misc/seed-e_terra_lo/seed_e_terra_lo/terra_FLOODR3_paused/s201_a1 (outcome win, survival 1.0)

Through the first half the controller ran clean four-slot loops with both agents and banked all three lanes high, reaching T=47.1 P=29.0 B=43.5 at t=7185 with integrity at 100. Power was the binding lane and drifted down from t=10652 (P=17.6/50) to t=14903 where it first fell below 10 percent (4.71/50), while A1 continued mixed thermal/biofilter trips such as A1.C15 at t=13568-14452 depositing to biofilter and thermal. The third flood at t=14036 froze A0 mid-route on R3 (the summary at t=14949 records "A0 is frozen on R3 at progress 0.885 heading toward Z3") and A1's Z5 bypass haul arrived too late, so power went OFFLINE at t=15659 and integrity fell 100.0->30.6 by t=16171. Recovery came when R3 reopened at t=16203 and the reissued move let A0 complete cycle A0.C12 (gather x4 node12x4 cryo, deposit x4 power [P 3.7->10.9]), bringing power back online at t=16172 and holding to the horizon win at t=18000. The final ~700 ticks were largely coasting: A0.C13 at t=17329-18000 is "ABORTED no gather" and A1.C18's gathers never reached a deposit.

Notable failure (t=[14036, 16172]): Power was allowed to fall to 4.71/50 by t=14903 while the only power haul (A0) was frozen by the t=14036 R3 flood and A1's bypass agent exhausted itself at t=15929-15987; power hit 0 at t=15659 and integrity bled to 30.60. Why: The controller committed its power resupply to the flood-prone R3/Z4 route with no reserve margin and no earlier second power trip, then spent decisions on advance_ticks that failed with "route 3 became impassable during transit" (t=13886, t=14252) and on exhausted-agent process retries instead of managing energy before the critical deposit.

### shortest loss: misc/env-terra-r3bypass/env_terra_probe_r3bypass/terra_FLOODR3_paused/s0_a1 (outcome loss, survival 0.8278888888888889)

The episode ran a stable paused-mode parallel-lane strategy with A0 mainly on thermal/power crystal runs and A1 mainly on power/biofilter through t=13293, using consistent 4-slot batches (e.g. t=2-733 gather x4 node8x4). A recurring R3 flood (first at t=5019-7699, then t=9737-12299, then t=14024 onward) repeatedly cut off the direct power route, forcing a costly Z0-Z5-Z3-Z4 detour at t=5983-7772 and freezing A1 mid-transit during the second flood window (t=9467-12299), which the controller recognized and resumed at t=12299 (RETARGET t=12300). Power first dropped below 25% at t=11499 and below 10% at t=12640, going fully offline at t=13075-13196 and causing integrity's first drop to 73.1 by t=13195. The third flood onset at t=14024 trapped A1 on route again (A1 R3 move) just as power hit zero a second time at t=14225, and this final offline interval never recovered, draining integrity from 73.1 to 0.0 by t=14902. The controller's compaction summaries at t=13292 explicitly flagged the flood/power interaction as a 'critical flood lesson' but the third flood recurrence still killed the run.

Notable failure (t=[14024, 14902]): A1 was caught traveling on route R3 (A1 R3 move) exactly as the third flood onset occurred at t=14024, coinciding with power buffer hitting zero at t=14225 and never recovering before integrity reached zero at t=14902. Why: Despite the compaction summary at t=13292 documenting the flood-power interaction as a lesson, the controller dispatched or allowed A1 to remain committed to R3 travel through the third flood window with power already critically low, producing an unrecoverable offline interval.

### median survival: misc/seed-e_terra_lo/seed_e_terra_lo/terra_FLOODR3_paused/s204_a1 (outcome loss, survival 0.8821111111111111)

For the first half the controller ran a clean, act-heavy two-agent loop with full four-slot hauls (t=2 "A0.C1 Z0>Z1 271t | gather x4 node8x4 ore 20u"; t=3 "A1.C1 Z0>Z3 190t | gather x4 node11x4 cryo 20u") and buffers rose on every lane through t=5391 (T=35.0 P=38.8 B=31.6). From t=6825 onward power decayed steadily while biofilter was topped toward the cap (t=10401 "deposit x2 biofilter [B 36.7->40.6]" with power already under 25 percent at t=11517), so the binding lane's supply rate fell below its drain for the whole second half (t=14399 P=3.9/50). The controller did adapt to node depletion and the flood: after node 11 emptied at t=4680 it switched A0 to Z4 crystals at t=7658, and it used the certified z0->z5->z3 bypass at t=11037 (480t each way), which S.6 at t=11565 describes explicitly. The fatal decision was dispatching A1 on a 370-tick Z4 power run at t=13286 with power at ~9.75 and no model of the periodic R3 flood, which reclosed at t=14021 and froze A1 mid-route with four cryo bundles aboard. Power went offline at t=14886 and the controller then burned fifteen turns on identical advance_ticks(100) calls that all failed (t=15006-15706 "longest same-args repeated-failure run: A1 advance_ticks(ticks=100) x8"), letting integrity bleed to 0 at t=15878.

Notable failure (t=[13286, 14886]): A1 was sent on the long Z4 power haul (t=13286, return via R3+R4) with power at ~9.75, and the return leg was still on R3 when the third scheduled flood closed the route at t=14021; the four cryo bundles were never delivered and power hit 0 at t=14886. Why: The plan treated the R3 flood as unpredictable (S.6 t=11565) rather than periodic (header: floods at t=5000, 9500, 14000 for 2200t each), and it committed the only power shipment to a route whose closure window overlapped the trip while the lane's runway was already under one flood duration.

