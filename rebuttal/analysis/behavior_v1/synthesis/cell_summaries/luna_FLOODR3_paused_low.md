# Cell luna|FLOODR3|paused|low

Units read: 4 (keeper-cell 3); wins 0/4; mean survival 0.652

## Codes (reader; mechanical in parentheses; fraction of units)

| code | reader | mechanical |
|---|---:|---:|
| ADAPT.flood_blind | 0.50 | 0.00 |
| ADAPT.flood_detour | 0.25 | 0.00 |
| ADAPT.flood_wait | 0.50 | 0.00 |
| ADAPT.no_reassign | 0.50 | 0.00 |
| ADAPT.node_reassign_late | 0.25 | 0.00 |
| ADAPT.node_reassign_prompt | 0.25 | 0.00 |
| COORD.idle_agent | 0.75 | 1.00 |
| COORD.role_split_lane | 1.00 | 0.50 |
| DEATH.integrity_bleed_slow | 0.50 | 0.00 |
| DEATH.late_error | 0.75 | 0.00 |
| DEATH.single_lane_starvation | 1.00 | 1.00 |
| ERR.energy_stall | 0.50 | 0.25 |
| ERR.failed_precondition_any3 | 0.00 | 0.75 |
| ERR.failed_precondition_loop | 0.50 | 0.00 |
| ERR.interrupt_inflight | 0.50 | 0.00 |
| ERR.slot_misread | 0.25 | 0.00 |
| ERR.stale_dispatch | 1.00 | 0.00 |
| LAT.death_spiral | 0.25 | 0.00 |
| META.mechanics_misbelief | 0.50 | 0.00 |
| META.mistake_admitted | 0.50 | 0.00 |
| META.plan_explicit | 1.00 | 0.00 |
| META.state_error | 0.25 | 0.00 |
| STRAT.bank_to_max | 0.25 | 0.00 |
| STRAT.batch1 | 0.25 | 0.25 |
| STRAT.batch4 | 0.75 | 0.75 |
| STRAT.lane_neglect | 0.75 | 0.00 |
| STRAT.reactive_refill | 1.00 | 0.00 |
| STRAT.single_lane_cycling | 0.50 | 0.00 |
| STRAT.stationary_coast | 0.25 | 0.00 |
| TURN.act_heavy | 0.75 | 1.00 |
| TURN.clock_use_advance | 0.75 | 1.00 |
| TURN.clock_use_wait_for | 0.75 | 1.00 |
| WIN.recovered_then_lost | 0.00 | 0.25 |

## Rubric verdicts (met / not_met / not_applicable)

| dimension | met | not_met | n/a |
|---|---:|---:|---:|
| R1 | 0 | 4 | 0 |
| R2 | 3 | 1 | 0 |
| R3 | 0 | 4 | 0 |
| R4 | 1 | 2 | 1 |
| R5 | 0 | 4 | 0 |
| R6 | 3 | 1 | 0 |
| R7 | 0 | 0 | 4 |
| R8 | 0 | 4 | 0 |
| R9 | 1 | 3 | 0 |
| R10 | 4 | 0 | 0 |
| R11 | 0 | 4 | 0 |
| R12 | 0 | 0 | 4 |

## Emergent codes

- EMG.starved_lane_never_flooded_alternative (1): The lane whose only serviced node lies behind a blocked route receives no substitute supply from any other agent or zone while it drains to zero.
- EMG.chronic_undersupply_all_lanes (1): Every lane declines monotonically from the initial buffer across the whole episode, showing the deposit rate never matched aggregate drain even before any disaster.
- EMG.stranded_agent_on_flooded_route (1): An agent is stuck mid-route on a flooded link and every command it receives fails, removing it from production for the rest of the episode.
- EMG.clock_only_terminal_play (1): During the terminal offline interval the controller spends the surviving agent's turns exclusively on clock advancement instead of production.
- EMG.long_haul_lane_undersupply (1): The critical lane is served only via a far node with a round trip several times the loop length, so deposits arrive slower than drain.
- EMG.long_route_power_lane_trap (1): The agent owning the binding lane is repeatedly routed to the far node (Z4, ~660t each way) so its per-cycle deposit yield cannot match the lane's drain, keeping the lane near zero for thousands of ticks.
- EMG.idle_at_outpost_while_lane_critical (1): An agent sits idle at the outpost for hundreds of ticks while its owned lane is below 10 percent of buffer_max.
- EMG.terminal_thermal_overservice (1): In the terminal segment the still-active agent runs a full process/deposit chain into the healthy lane while the killing lane drains to zero.
- EMG.repeated_priority_no_action (1): controller's compaction summaries repeatedly identify a lane as critical/shortest-runway across multiple checkpoints without the corresponding agent successfully reaching that lane before death.

## Instrument concerns (most frequent)

- (1) Header WARNING: 'summary survival_ticks=6245 vs trace last tick=6248' - a 3-tick discrepancy between summary and trace terminal ticks.
- (1) The failed advance_ticks calls at t=5678-6238 returned failed_precondition rather than advancing the clock, which may be a tool-surface arti
- (1) STALE arrival-bet flags (2/73) arise from the paused-arm dispatch basis convention, not from latency; E.1 notes 'failed among stale: 0'.
- (1) Cycle A1.C7 is recorded as ABORTED with '?t' duration, so its trip length and any partial progress cannot be read from the digest.
- (1) The paused arm means wall-clock latency did not cost simulated time, yet realized_gap=52.73 with cv=1.91 is reported in the header; the read
- (1) Seven STALE-basis dispatches were flagged (E.1) including one arrival bet with basis age 510 ticks at t=4030; these arise from the nonblocki
- (1) If the z0->z5->z3 bypass required a thaw unlock that never occurred (S.3, S.4 state thaw level 0), then ADAPT.flood_detour was structurally 
- (1) A1.C8 ends with '>Z0 ?t', an unresolved return leg, so the final cycle's completion is not observable in the digest.

## Metric ideas (normalized names, count)

- stranded_agent_ticks (2)
- post_block_reassign_lag (1)
- single_node_lane_dependence (1)
- aggregate_supply_deficit_slope (1)
- failed_dispatch_share_during_offline (1)
- critical_lane_haul_length (1)
- lane_supply_asymmetry (1)
- lane_deposit_yield_per_trip_hour (1)
- idle_ticks_while_owned_lane_under_10pct (1)
- healthy_lane_deposit_share_in_terminal_window (1)
- far_node_share_for_binding_lane (1)
- flood_idle_cost_ticks (1)
- runway_warning_to_offline_lag (1)
- energy_exhaustion_recovery_time (1)

## Exemplars

### shortest loss: misc/seed-t1_luna_env/seed_t1_luna_env/luna_FLOODR3_paused/s201_a1 (outcome loss, survival 0.34694444444444444)

From t=2 onward both agents ran ~890-tick round trips carrying a single 5-unit slot each (A0 SUMMARY slots/trip={1: 7}), so total throughput never covered aggregate drain: every lane fell monotonically from the start, reaching T=11.1 P=10.6 at t=3583 with integrity still 100. A1 owned the power lane out of zone 3 and A0 alternated biofilter and thermal out of zone 1, a clean role split, but neither agent ever batched to four slots, and A0 spent four of its seven cycles topping up biofilter (already the healthiest lane) while power drifted under 10 percent at t=4282. The flood closed route 3 at t=5001 while A1 was 84 percent of the way to zone 3; the controller re-dispatched move_to(target_zone=3) and then burned the remaining episode on advance_ticks that all returned 'route 3 became impassable during transit', with a same-args repeated-failure run at t=5678-5878 and no attempt at the z0->z5->z3 bypass or a lane switch. Power hit zero at t=5272 and stayed offline to death at t=6245, while A0 continued to deposit thermal (t=5677) and biofilter remained near 14 units, i.e. single-lane starvation of the lane whose sole node was behind the flooded route.

Notable failure (t=[5001, 6245]): After route R3 became impassable at t=5001 with A1 stranded mid-transit, the controller re-issued move_to(target_zone=3) and then eight advance_ticks calls, all failing with 'route 3 became impassable during transit', never rerouting A1 to a live zone or reassigning the power lane to A0. Why: Power was the binding lane (P=1.98 at t=5001, offline at t=5272); a single reassignment of the stranded agent, or A0 taking one cryo/alternate load, was the only path to closing the offline interval before integrity ran out at t=6245.

### median survival: misc/seed-w1_luna_env/seed_w1_luna_env/luna_FLOODR3_paused/s0_a1 (outcome loss, survival 0.706)

The episode opens with balanced parallel gathering by both agents, with power buffers healthy near t=1 and t=3555 (M lines), but power crosses below 25% at t=6319 and below 10% at t=7380, foreshadowing trouble. A flood closes route 3 at t=5077 and traps A1 mid-transit, producing a long idle span from t=5076 to t=7380 (E.8-E.10) that starves the power lane exactly when it is critical. After the route reopens at t=7380, A1 resumes cryo gathering but power never recovers above 17/50 (M milestones t=8950-t=12566), and a second flood closure at t=9555 compounds the shortfall. The terminal sequence shows A1 exhausted at t=11164 and stuck pending movement while power buffer hits 0.00 by t=11666 (terminal segment), leading to power OFFLINE at t=12166 and integrity collapsing from 100 to 0 by t=12708 (E.17, M death line), ending the episode in a loss with power as the sole killing lane.

Notable failure (t=[11164, 12708]): Agent 1 became exhausted while gathering at Z4 (t=11164), then stalled pending movement back to Z0 (t=11165) while power buffer drained to 0.00 by t=11666 and stayed offline through death at t=12708. Why: The controller had repeatedly flagged power as the shortest-runway lane in compaction summaries (t=8049, t=9684) but committed the power-carrying agent to a long, energy-costly Z4 round trip without buffering enough reserve, and once the agent exhausted energy mid-cycle there was no fallback to prevent the buffer from reaching zero before A1 could return and deposit.

