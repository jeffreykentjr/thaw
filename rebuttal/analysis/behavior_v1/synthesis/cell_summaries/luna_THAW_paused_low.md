# Cell luna|THAW|paused|low

Units read: 7 (keeper-cell 4); wins 1/7; mean survival 0.721

## Codes (reader; mechanical in parentheses; fraction of units)

| code | reader | mechanical |
|---|---:|---:|
| ADAPT.drain_ramp_noticed | 0.57 | 0.00 |
| ADAPT.no_reassign | 0.14 | 0.00 |
| ADAPT.node_reassign_late | 0.14 | 0.00 |
| ADAPT.node_reassign_prompt | 0.71 | 0.00 |
| ADAPT.unlock_used | 0.29 | 0.00 |
| COORD.idle_agent | 0.71 | 0.71 |
| COORD.role_split_lane | 0.86 | 0.57 |
| COORD.symmetric | 0.14 | 0.29 |
| DEATH.integrity_bleed_slow | 0.86 | 0.00 |
| DEATH.late_error | 0.43 | 0.00 |
| DEATH.multi_lane_collapse | 0.43 | 0.43 |
| DEATH.single_lane_starvation | 0.43 | 0.43 |
| ERR.energy_stall | 0.43 | 0.43 |
| ERR.interrupt_inflight | 0.14 | 0.29 |
| ERR.slot_misread | 0.14 | 0.00 |
| ERR.stale_dispatch | 1.00 | 0.00 |
| LAT.death_spiral | 0.57 | 0.00 |
| META.mistake_admitted | 0.86 | 0.00 |
| META.plan_explicit | 1.00 | 0.00 |
| META.state_error | 0.43 | 0.00 |
| STRAT.batch1 | 0.57 | 0.29 |
| STRAT.batch2 | 0.29 | 0.29 |
| STRAT.batch4 | 0.43 | 0.43 |
| STRAT.lane_neglect | 1.00 | 0.00 |
| STRAT.reactive_refill | 0.71 | 0.00 |
| STRAT.single_lane_cycling | 0.43 | 0.00 |
| TURN.act_heavy | 0.57 | 1.00 |
| TURN.clock_use_advance | 0.57 | 1.00 |
| TURN.clock_use_wait_for | 0.57 | 1.00 |
| WIN.recovered | 0.14 | 0.14 |
| WIN.recovered_then_lost | 0.00 | 0.71 |

## Rubric verdicts (met / not_met / not_applicable)

| dimension | met | not_met | n/a |
|---|---:|---:|---:|
| R1 | 0 | 7 | 0 |
| R2 | 3 | 4 | 0 |
| R3 | 0 | 7 | 0 |
| R4 | 4 | 1 | 2 |
| R5 | 0 | 7 | 0 |
| R6 | 6 | 1 | 0 |
| R7 | 1 | 2 | 4 |
| R8 | 3 | 3 | 1 |
| R9 | 5 | 2 | 0 |
| R10 | 7 | 0 | 0 |
| R11 | 0 | 7 | 0 |
| R12 | 0 | 0 | 7 |

## Emergent codes

- EMG.idle_at_outpost_while_lane_critical (2): An agent sits idle at the outpost for hundreds of ticks while the binding lane is already below 10 percent of buffer_max.
- EMG.wait_for_dominant_clock_use (1): controller relies almost entirely on wait_for calls (rather than observe or advance_ticks) to pass simulated time between dispatches.
- EMG.late_power_starvation_after_thermal_focus (1): controller shifts both agents to thermal servicing late in the episode while power buffer drains unattended, causing power to reach zero shortly after thermal is stabilized.
- EMG.integrity_bleed_survived (1): Integrity falls to near zero through repeated offline intervals yet the horizon is reached, i.e. a win with almost no remaining margin.
- EMG.repeat_offline_same_lane (1): The same lane goes offline three or more separate times across the episode without the controller changing its service cadence enough to prevent recurrence.
- EMG.long_haul_node_choice (1): The controller keeps sending an agent to a distant zone (Z4, ~370-605t round trip) for the critical lane while a nearer live node for the same resource exists, lengthening the service loop.
- EMG.chronic_undersupply_no_batch_escalation (1): Buffers fall monotonically across the whole episode while trip batch size stays at 2 of 4 available slots, i.e. the controller never raises throughput in response to a visible deficit.
- EMG.partial_slot_processing (1): A trip returns with two gathered slots but only one is processed and deposited, wasting carried raw material.
- EMG.far_node_switch_too_late (1): The switch to the plentiful but distant node happens only after the lane it serves has already hit zero, so the longer round trip cannot recover the lane.
- EMG.long_haul_lane_lock (1): The single agent serving the binding lane commits to an ever longer round trip (Z4 via Z3) whose cycle time exceeds the lane's runway, so each successive deposit arrives with a lower pre-deposit buffer.
- EMG.unlocked_zone_unused (1): Thaw-gated zones become accessible and are acknowledged in the summary but never visited before death.
- EMG.long_route_power_exposure (1): controller repeatedly sends the power-lane agent on long round trips (Z4/Z5) while power buffer is already critically low, extending the time power stays at risk before replenishment.

## Instrument concerns (most frequent)

- (1) Terminal segment shows A0's final move_to(target_zone=0) still 'pending' at t=5822 when the episode ends at t=5879, so the digest cannot con
- (1) STALE flags (t=272, t=559, t=1991) indicate dispatch decisions based on outdated action-status assumptions, a clock/harness artifact rather 
- (1) 13/216 dispatch turns flagged STALE (E.1), indicating the harness's paused-mode clock bookkeeping produced dispatches whose observation basi
- (1) Terminal segment shows A0 stuck in exhausted loops issuing repeated failed process/advance_ticks calls (E.9-E.13), suggesting the controller
- (1) This is a paused arm, so the reported realized_gap=46.58 does not cost simulated time; latency codes and R7 are not applicable and idle frac
- (1) 26/369 dispatches carried a STALE basis with basis age p50=60 max=461 ticks even in the paused arm, which suggests the observation surface g
- (1) S.5 at t=11138 states 'Integrity remains 100' while E.12 shows integrity beginning to fall at t=11499; the disagreement may be a checkpoint-
- (1) The X step list was moved to a sidecar (compressed=X step list moved to sidecar), so per-dispatch STALE flags and the exact in-flight interr

## Metric ideas (normalized names, count)

- lane_offline_recurrence_count (1)
- exhaustion_stall_ticks (1)
- cross_lane_reserve_at_pivot (1)
- dual_exhaustion_window (1)
- critical_lane_haul_length_ratio (1)
- idle_partner_during_offline_share (1)
- integrity_floor_margin (1)
- stale_dispatch_failure_rate (1)
- slot_fill_ratio (1)
- carried_slots_unprocessed (1)
- reassign_lag_after_node_depletion (1)
- deposit_rate_slope_vs_drain (1)
- lane_cycle_time_vs_runway_ratio (1)
- idle_ticks_while_lane_below_10pct (1)
- critical_lane_helper_reassign_lag (1)

## Exemplars

### win: misc/seed-t1_luna_env/seed_t1_luna_env/luna_THAW_paused/s201_a1 (outcome win, survival 1.0)

The controller ran a clean lane split from the start: A0 on thermal ore (with biofilter side trips) and A1 on cryo for power, at four slots per trip on most cycles, e.g. A0.C2 at t=1497-2804 gather x4 node7x4 ore 20u and A1.C3 at t=2200-3092 gather x4 node10x4 cryo 20u. Through the first half the buffers oscillated but stayed online (t=8987 50% T=32.4/50 P=13.9/50 B=16.1/50 I=100.0), largely because A1 kept banking power in ~11-unit increments. The break came when A1 was sent on the long Z4 haul while power was already at 2.34/50 (t=10166 power first < 10% of max) and then exhausted energy (t=9565 A1 process -> exhausted); power hit zero at t=11499 and integrity dropped from 100 to 42.2 before the lane came back at t=11764. Two more short power outages followed at t=13656 and t=16399, taking integrity to its floor of 3.70 at t=16519, so the win at t=18000 was by a margin of about three integrity points. Adaptation was real but late: the thaw unlocks were exploited (A1.C11 to Z5 at t=11861, A0.C13 to Z6 at t=14617) only after the first outage, and node depletions at t=14146 and t=14211 were reassigned within one loop.

Notable failure (t=[11499, 11764]): Power drained to zero at t=11499 while A1 was still on route R3 returning from the distant Z4 haul, and the two recovery deposits at t=11580 and t=11642 failed as failed_precondition on stale bases, extending the 265-tick outage and costing 58 integrity. Why: The controller committed the power specialist to a ~600-tick round trip (A1.C10 Z0>Z4 605t) with power already under 10 percent, left A0 idle at base rather than covering the lane, and then dispatched deposits against observation bases showing a process still in flight, so raw cryo was targeted at the power subsystem.

### shortest loss: misc/env-luna/env_luna/luna_THAW_paused/s0_a1 (outcome loss, survival 0.32661111111111113)

The controller ran a rough role split with A0 favoring thermal/power trips and A1 favoring power/biofilter trips (t=2-4978, t=3-5879), but power buffer repeatedly crashed to zero starting at t=3986 and cycled through three short offline intervals (t=3986-4106, t=4665-4978, t=5376-5496) before going offline permanently at t=5879 alongside thermal. Agent 1 suffered an energy_stall at t=2282-2384 that stalled a critical process during the run-up to the first power outage, and both agents experienced interrupted in-flight actions (t=965, t=4378) that likely cost cycle time. Integrity began draining at t=3986 and fell in a stair-step pattern through each subsequent power outage (t=4665-4978, t=5376-5495) until reaching zero at t=5879, when both thermal and power were simultaneously offline (t=5879). The compaction summary at t=3588 explicitly names power as most urgent and lists interruption and exhaustion as encountered problems, showing the model was aware of its own mechanical mistakes but could not prevent the terminal multi-lane collapse at t=5879.

Notable failure (t=[3986, 5879]): Power buffer went offline three times (t=3986-4106, t=4665-4978, t=5376-5496) before permanently failing alongside thermal at t=5879, driving integrity from 100 to 0. Why: The lane_mix shows A0 devoting only 3 of 9 cycles to power while thermal and biofilter absorbed more attention (t=0-5879 A0 SUMMARY), and repeated exhaustion (t=2282-2384) and interruption events (t=965, t=4378) delayed the return-and-deposit cadence needed to keep power's short runway serviced.

### median survival: misc/seed-w2_luna_env/seed_w2_luna_env/luna_THAW_paused/s201_a1 (outcome loss, survival 0.7443888888888889)

The controller set a clean two-lane split early and held it across all five compactions: A0 ran ore/xenoflora out of Z1 for thermal and biofilter while A1 ran cryo for power (S.1 at t=2150, restated at t=11755), and buffers were comfortable through the first third (t=3600 T=28.8 P=28.1 B=15.6, integrity 100). The failure was throughput, not mechanics: trips carried 2 or 3 slots rather than 4 (A0 slots/trip={2: 6, 3: 7} at t=0-13399) and each agent idled about a third of the episode (A1 idle=4658t), so deposit cadence never matched the ramping drains. When node 10 depleted, A1 was correctly reassigned to Z4 at t=6421, but the Z4 round trip is 370t each way, and power sank from 15.3 at t=7610 to 4.8 by t=9101 and to 0.0 at t=11190 while A1 was still in transit. Power then went offline three times (t=11190-11310, t=11948-12308, t=13247 onward) and integrity bled from 100 at t=11190 to 0.00 at t=13399, with A1 still departing on a single-slot cryo trip at t=13057 while P read 0.00. The controller diagnosed the problem in the t=11755 summary ("power 1.35 (critical, online but near failure)") but changed nothing structural: it kept 3-slot trips and long hauls instead of raising batch size, pausing thermal service, or using both agents on power.

Notable failure (t=[9101, 11190]): With power below 10 percent of max at t=9921 (4.77/50), A1 was dispatched on another 370t-each-way Z4 cryo trip carrying only 3 slots, and power hit 0.00 at t=11190 while the agent was still moving. Why: The chosen node's round trip (about 740t plus processing) exceeded power's remaining runway, and a 3-slot batch delivered less than one loop of drain; the fix (closer node 10, four slots, or a second agent on power) was available and named in the model's own summaries.

