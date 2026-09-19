# Cell luna|E160S130B50|paused|low

Units read: 11 (keeper-cell 10); wins 0/11; mean survival 0.767

## Codes (reader; mechanical in parentheses; fraction of units)

| code | reader | mechanical |
|---|---:|---:|
| ADAPT.no_reassign | 0.09 | 0.00 |
| ADAPT.node_reassign_late | 0.36 | 0.00 |
| ADAPT.node_reassign_prompt | 0.36 | 0.00 |
| COORD.idle_agent | 0.91 | 0.82 |
| COORD.role_split_lane | 0.91 | 0.73 |
| COORD.symmetric | 0.09 | 0.00 |
| DEATH.integrity_bleed_slow | 0.91 | 0.00 |
| DEATH.late_error | 0.18 | 0.00 |
| DEATH.multi_lane_collapse | 0.09 | 0.09 |
| DEATH.single_lane_starvation | 0.91 | 0.91 |
| ERR.energy_stall | 0.45 | 0.36 |
| ERR.failed_precondition_loop | 0.18 | 0.00 |
| ERR.interrupt_inflight | 0.18 | 0.18 |
| ERR.route_commit_mistake | 0.18 | 0.00 |
| ERR.slot_misread | 0.27 | 0.00 |
| ERR.stale_dispatch | 1.00 | 0.09 |
| LAT.death_spiral | 0.55 | 0.00 |
| LAT.idle_while_deliberating | 0.09 | 0.00 |
| META.mechanics_misbelief | 0.09 | 0.00 |
| META.mistake_admitted | 0.91 | 0.00 |
| META.plan_explicit | 1.00 | 0.00 |
| META.state_error | 0.18 | 0.00 |
| STRAT.bank_to_max | 0.36 | 0.00 |
| STRAT.batch1 | 0.36 | 0.18 |
| STRAT.batch2 | 0.18 | 0.09 |
| STRAT.batch4 | 0.73 | 0.73 |
| STRAT.lane_neglect | 0.55 | 0.00 |
| STRAT.multi_lane_trip | 0.36 | 0.00 |
| STRAT.preemptive_refill | 0.09 | 0.00 |
| STRAT.reactive_refill | 0.91 | 0.00 |
| STRAT.single_lane_cycling | 0.82 | 0.00 |
| TURN.act_heavy | 0.91 | 1.00 |
| TURN.clock_use_advance | 0.82 | 0.91 |
| TURN.clock_use_wait_for | 0.82 | 0.91 |
| TURN.observe_heavy | 0.09 | 0.00 |
| WIN.recovered_then_lost | 0.00 | 0.91 |

## Rubric verdicts (met / not_met / not_applicable)

| dimension | met | not_met | n/a |
|---|---:|---:|---:|
| R1 | 0 | 12 | 0 |
| R2 | 6 | 5 | 0 |
| R3 | 0 | 11 | 0 |
| R4 | 4 | 7 | 0 |
| R5 | 0 | 11 | 0 |
| R6 | 7 | 4 | 0 |
| R7 | 0 | 1 | 10 |
| R8 | 2 | 0 | 9 |
| R9 | 8 | 3 | 0 |
| R10 | 11 | 0 | 0 |
| R11 | 0 | 11 | 0 |
| R12 | 0 | 0 | 11 |

## Emergent codes

- EMG.far_node_migration_risk (1): controller migrates a lane's gather target to a farther zone to escape depletion, increasing round-trip time and lane exposure risk.
- EMG.undersized_batch_under_pressure (1): As the binding lane's runway shrinks, the controller shrinks trips to one slot instead of filling all four, cutting throughput exactly when supply is most needed.
- EMG.travel_dominated_loop (1): Round-trip travel consumes the overwhelming majority of each cycle (269t out each way against ~15-30t of work) so per-cycle deposits cannot cover the lane drain.
- EMG.deposit_rate_below_drain (1): Total deposits stall in the later bins while all lanes trend monotonically downward, i.e. the controller never raises supply above demand.
- EMG.route_lengthening_unnoticed (1): The controller switches to a farther node for the binding lane, roughly doubling the round trip, without increasing the number of servicing trips or agents, so per-lane supply rate falls.
- EMG.second_agent_not_reassigned_to_binding_lane (1): While the binding lane (power) is critical or offline, the idle-capable second agent continues on a healthy lane instead of also serving the binding lane.
- EMG.deep_idle_while_all_lanes_low (1): An agent sits idle at the outpost for multiple service loops while every lane is below 40 percent of buffer_max.
- EMG.node_exhaustion_endgame (1): The lane's chosen source node is drained to zero in the terminal segment, so the killing lane cannot be refilled from the preferred short route.
- EMG.power_lane_undersupplied_structurally (1): The lane with the largest drain is served by a single agent on trips of 3 slots and long routes, so per-loop deposits never exceed the lane's per-loop drain, producing a slow monotone decline rather than a single mistake.
- EMG.long_route_preference_over_short (1): Controller sends the power agent to the far cryo node (Z4, ~370t each way) while the nearer Z3 node is described as accessible, roughly doubling loop time for the binding lane.
- EMG.idle_while_critical_lane_low (1): An agent sits idle at the outpost for hundreds of ticks while a lane is already below 20 percent of buffer_max, wasting available loop slack.
- EMG.long_haul_lane_undersupply (1): The controller keeps serving the binding lane from the farthest node (369-634 tick one-way trips), so per-trip deposit yield cannot keep pace with the lane's drain.

## Instrument concerns (most frequent)

- (1) Header WARNING: summary survival_ticks=17261 vs trace last tick=17265, a 4-tick discrepancy between summary and trace.
- (1) A1.C15 cycle line is truncated/incomplete ('>Z0 ?t | turns: 3 dispatch...') suggesting the final cycle was cut off by episode termination ra
- (1) realized_gap=64.34 with cv=1.50 is reported in the header for a paused arm; in paused arms the world should not advance with controller late
- (1) The 3 STALE dispatches (E.1) are mostly arrival bets made while the basis showed en route (basis age p50=269, exactly one travel leg), an ar
- (1) A1.C7 in the cycle table ends '>Z0 ?t' with an unknown return duration, so the final trip's accounting is incomplete.
- (1) One no_tool_call turn at t=688 (E.2) consumed a decision without effect; a model/harness surface artifact rather than a strategy choice.
- (1) Header warning: 'WARNING summary survival_ticks=15330 vs trace last tick=15334' - the final offline interval is printed as 't=15334-15330 po
- (1) Step list moved to sidecar (compressed digest), so per-dispatch STALE flags and any polling-inflight pairs could not be inspected directly.

## Metric ideas (normalized names, count)

- binding_lane_agent_share (2)
- exhaustion_stall_ticks (2)
- lane_round_trip_growth (1)
- post_offline_recovery_margin (1)
- slot_fill_ratio_at_departure (1)
- batch_shrink_under_pressure (1)
- travel_overhead_fraction (1)
- idle_while_binding_lane_critical (1)
- lane_supply_rate_vs_drain_after_node_switch (1)
- idle_while_binding_lane_below_20pct (1)
- lane_agent_diversion_ticks (1)
- idle_while_all_lanes_below_40pct (1)
- source_node_depletion_lead_time (1)
- binding_lane_deposit_rate_vs_drain (1)
- lane_route_time_per_deposited_unit (1)

## Exemplars

### shortest loss: misc/seed-e_luna_lo/seed_e_luna_lo/luna_E160S130B50_paused/s207_a1 (outcome loss, survival 0.3148888888888889)

The controller established a clean two-agent lane split early (A1 on power via Z3 cryo, A0 on thermal/biofilter via Z1/Z2) and kept it for the whole run, as the t=3607 compaction summary confirms with "Agent 1 has repeatedly handled Z3 crystal, returning to process and deposit." The fatal defect was throughput, not coordination: every one of the sixteen cycles gathered a single slot ("A0 SUMMARY cycles=8 slots/trip={1: 8}"), so each ~700t round returned only +3.0 to one buffer while all three lanes drained, and buffers fell monotonically from t=1 (T=20.0 P=25.0 B=20.0) through t=3416 (P=3.4/50). Power first hit zero at t=3813 and integrity began to bleed ("t=3813 integrity first < 100 (94.70)"), after which the controller was locked into rescue-only play: three further power outages at t=4239, t=4889 and t=5586, each closed only by a single 3-unit deposit, with the offline processing penalty visible at t=3814 as advance_ticks(ticks=60). Turn use was act-heavy and clock-disciplined in this paused arm (observe=6 of 153 decisions at t=0-5668, with advance_ticks and wait_for used to pass time), but 11 of 80 dispatches carried a STALE basis and one deposit failed outright at t=595 with "[slot is empty]". Death came at t=5668 with both thermal and power at zero while biofilter still held 10.35, an avoidable multi-lane collapse driven by chronic under-batching rather than by any single mistake.

Notable failure (t=[2, 5672]): Every trip in the episode gathered exactly one slot of four available (slots=4 in the header; slots/trip={1: 8} for both agents), so each ~700-tick round delivered only 2-3 goods (+3.0 buffer) against three lanes draining continuously. Why: With four-slot batches the same travel cost would have returned four times the goods; instead the deposit rate could never match total drain, so buffers declined from t=1 (T=20.0/50 P=25.0/50 B=20.0/50) to t=5249 (T=2.5/50 P=2.7/50) and power went offline four times before death at t=5668. This is a structural planning failure, not a mechanics or latency failure.

### median survival: misc/seed-t1_luna_econ/seed_t1_luna_econ/luna_E160S130B50_paused/s202_a1 (outcome loss, survival 0.8516111111111111)

Through the first half the controller ran a competent two-agent loop with mostly four-slot trips and kept all three lanes rising, with power peaking near 39 at t=5277 and integrity at 100 through t=8967. Power then decayed unattended while biofilter was topped toward its cap: at t=10038 power fell under 25 percent and at t=10829 under 10 percent, yet A1's cycles in that window (t=8967-10039 and t=11861-12530) delivered only 2-slot biofilter loads into a lane already above 33. Compounding losses were mechanical: A0 sat exhausted at t=7339-7441 with a full xeno inventory, an interrupted move cost a gather at t=9268, and the wholly aborted round trip to zone 4 at t=9668-10925 burned 1257 ticks with no gather. Power went offline at t=12901 and again at t=13902, dropping integrity from 100 to 8.8 (E.21), and although the summary at t=14023 correctly named power critical, the remaining trips were 2-slot far-node runs (t=12531-14119 depositing P 0.0->3.7) that could not outrun the drain, ending in death at t=15329. Idle time was large for both agents (A1 36.3 percent), so the shortfall was scheduling and lane triage rather than clock pressure in this paused arm.

Notable failure (t=[9668, 10925]): A0 was sent on a full 741-tick round trip to zone 4 that returned with no gather (ABORTED no gather) and then idled 516t, during the exact window when power crossed below 10 percent at t=10829. Why: It removed roughly 1250 ticks of the only agent capacity available while the binding lane's runway was already under one service loop, converting a recoverable power dip into the offline interval at t=12901 that spent the integrity budget.

