# Cell luna|E160S130B50|paused|high

Units read: 6 (keeper-cell 6); wins 6/6; mean survival 1.000

## Codes (reader; mechanical in parentheses; fraction of units)

| code | reader | mechanical |
|---|---:|---:|
| ADAPT.node_reassign_late | 0.17 | 0.00 |
| ADAPT.node_reassign_prompt | 0.83 | 0.00 |
| COORD.idle_agent | 0.50 | 0.67 |
| COORD.role_split_lane | 0.83 | 0.33 |
| COORD.symmetric | 0.17 | 0.17 |
| ERR.energy_stall | 0.67 | 0.67 |
| ERR.failed_precondition_any3 | 0.00 | 0.33 |
| ERR.failed_precondition_loop | 0.17 | 0.00 |
| ERR.interrupt_inflight | 0.67 | 0.67 |
| ERR.route_commit_mistake | 0.17 | 0.00 |
| ERR.slot_misread | 0.50 | 0.00 |
| ERR.stale_dispatch | 1.00 | 0.33 |
| LAT.idle_while_deliberating | 0.17 | 0.00 |
| LAT.thrash | 0.17 | 0.00 |
| META.mechanics_misbelief | 0.17 | 0.00 |
| META.mistake_admitted | 1.00 | 0.00 |
| META.plan_explicit | 1.00 | 0.00 |
| META.state_error | 0.33 | 0.00 |
| META.summary_capped | 0.00 | 0.83 |
| META.summary_unavailable | 0.33 | 0.33 |
| STRAT.bank_to_max | 1.00 | 0.00 |
| STRAT.batch1 | 0.17 | 0.00 |
| STRAT.batch4 | 1.00 | 1.00 |
| STRAT.lane_neglect | 0.33 | 0.00 |
| STRAT.multi_lane_trip | 1.00 | 0.00 |
| STRAT.preemptive_refill | 0.50 | 0.00 |
| STRAT.reactive_refill | 0.33 | 0.00 |
| STRAT.single_lane_cycling | 0.83 | 0.00 |
| STRAT.stationary_coast | 0.33 | 0.00 |
| TURN.act_heavy | 1.00 | 1.00 |
| TURN.clock_use_advance | 1.00 | 1.00 |
| TURN.clock_use_wait_for | 1.00 | 1.00 |
| WIN.clean | 0.50 | 0.50 |
| WIN.recovered | 0.50 | 0.50 |

## Rubric verdicts (met / not_met / not_applicable)

| dimension | met | not_met | n/a |
|---|---:|---:|---:|
| R1 | 1 | 5 | 0 |
| R2 | 6 | 0 | 0 |
| R3 | 0 | 6 | 0 |
| R4 | 0 | 6 | 0 |
| R5 | 0 | 6 | 0 |
| R6 | 6 | 0 | 0 |
| R7 | 0 | 0 | 6 |
| R8 | 1 | 0 | 5 |
| R9 | 2 | 4 | 0 |
| R10 | 5 | 1 | 0 |
| R11 | 3 | 3 | 0 |
| R12 | 0 | 0 | 6 |

## Emergent codes

- EMG.energy_gated_idle (2): Controller intentionally holds an agent idle at the outpost to regenerate energy rather than dispatching, and states the reason.
- EMG.power_lane_chronic_deficit (1): One lane (power) trends monotonically downward across the whole episode despite receiving the most deposits, so the controller wins only by repeatedly rescuing it from near zero.
- EMG.long_haul_regression (1): After a near node depletes the controller substitutes a much longer round trip (Z4, 370t each way) for the same lane, lengthening the service loop and shrinking effective supply rate rather than splitting the lane between agents.
- EMG.energy_budget_blindness (1): Repeated dispatch of an agent onto long routes at low energy, producing exhaustion stalls at the outpost that block processing already-carried goods.
- EMG.power_lane_undersupply_drift (1): One agent's per-loop deposits into its owned lane deliver less than the lane's drain over the loop, so the lane declines monotonically across many cycles despite continuous service.
- EMG.long_route_choice_cost (1): Controller keeps an agent on a longer round-trip route (Z4, ~370t each way) after the nearer node regenerates, lengthening the power service loop while the lane is critical.
- EMG.idle_recharge_gating (1): The controller deliberately parks an agent at the outpost to regenerate energy, producing long idle spans while the lane it serves is draining.
- EMG.role_reassignment_midrun (1): The controller deliberately swaps which agent owns which lane partway through the episode, and the swap persists in later summaries.
- EMG.long_haul_node_switch (1): Controller abandons a near, high-quality but depleting node for a far, abundant node, accepting a much longer round trip for guaranteed full batches.
- EMG.binding_lane_slow_bleed (1): The drain-binding lane (power) trends monotonically downward over the second half of the episode without ever going offline, so the win is achieved on a shrinking margin rather than a stable one.
- EMG.route_lengthening_drift (1): The power agent's round trip lengthens over the episode as the near node depletes and it moves to a farther node, cutting deposits per 1000 ticks on the binding lane.
- EMG.exhaustion_process_loop (1): Repeated process/advance dispatches to an exhausted agent that all fail with the same 'agent is exhausted' error over a short window, burning turns instead of resting the agent.

## Instrument concerns (most frequent)

- (1) E.1 reports 20/438 dispatches with a stale basis and basis age up to 604 ticks even in a paused arm, so some staleness is a tool-surface art
- (1) E.29 at t=17064 is a provider-side truncation (provider_response -> truncated_output_retry status=incomplete/max_output_tokens) occurring 80
- (1) The step list was moved to a sidecar (compressed=X step list moved to sidecar), so per-dispatch STALE flags and any polling-in-flight patter
- (1) Nine compactions with tokens_before ~121000 each mean the controller re-derived plan and map facts nine times; the summary yield estimates d
- (1) Idle thresholds in the cycle table use 'threshold 25t of loop 500t', so reported idle fractions of 37.7 percent and 31.1 percent depend on t
- (1) Five of ten compaction summaries were CAPPED (E.2, E.3, E.17 140 chars, E.37, E.39), and S.4 at t=5075 is truncated mid-sentence ('Agent 1 s
- (1) The step list was moved to a sidecar ('compressed=X step list moved to sidecar'), so per-dispatch STALE flags cited in E.1 cannot be individ
- (1) A1.C14 ends with '>Z0 ?t', an unresolved transit duration, so the t=12909-13435 cycle boundary and the t=13435 move retarget are only partly

## Metric ideas (normalized names, count)

- lane_supply_deficit_slope (1)
- lane_travel_cost_per_delivered_unit (1)
- exhaustion_stall_ticks (1)
- critical_lane_dispatch_share (1)
- lane_net_flow_per_loop (1)
- route_length_after_depletion (1)
- idle_while_owned_lane_runway_low (1)
- energy_stall_ticks (1)
- binding_lane_min_runway_share (1)
- cross_lane_bank_excess_units (1)
- energy_gated_idle_share (1)
- far_node_switch_lag (1)
- binding_lane_deposit_rate_trend (1)
- trip_leg_duration_drift (1)
- cross_lane_reallocation_lag (1)

## Exemplars

### win: misc/seed-e_luna_hi/seed_e_luna_hi/luna_E160S130B50_paused/s201_a1 (outcome win, survival 1.0)

This paused E160S130B50 episode is a win at t=18000 but a badly eroded one: integrity holds at 100 until t=15535 and then falls twice, to 79.2 and to a floor of 48.80 at t=17991, because power hit zero at t=15535-15656 and again at t=17871-17992. Batching is ideal throughout (A0 SUMMARY slots/trip={4: 15}, A1 slots/trip={4: 16}) and both agents work every lane, but power runway is never rebuilt: it is already under 25 percent at t=9761, under 10 percent at t=11299, and sits at 4.1/50 at t=14214 while biofilter is banked to 39.0 at the end of A1.C10 (t=7171-9761) and stays above 30 for the rest of the run. The proximate cause of the deficit is loop length: node 10 in Z3 depleted at t=7424, and the controller reassigned power to node 11 in Z4 within one loop (A0.C8 at t=8956) but the Z4 round trip is 370t each way, so each power delivery costs roughly triple the travel while the drain (0.00984) is unchanged. Secondary drag comes from energy management: A1 stalled four times on process at t=8198-8321 and three more times at t=15752-15755 with a full xeno inventory, and 20/438 dispatches carried a stale basis (E.1), including the t=6770 inventory-full gather failure. Idle is high for a paused arm (A0 idle=6792t 37.7 percent, A1 5600t 31.1 percent), so the controller had turns available to add power trips and instead let both agents sit while power drifted toward zero.

Notable failure (t=[14214, 15656]): Power was allowed to run from 4.1/50 at t=14214 to zero at t=15535 while the only inbound power load was A0's 740-tick Z4 round trip (A0.C13, deposit x4 power [P 0.0->7.0]) and A1 was sent to Z1 for xenoflora (A1.C15, deposit x4 biofilter [B 27.9->35.2]) with biofilter already above 27. Why: With power drain 0.00984 and a Z4 loop of ~740 travel ticks plus process time, a single agent cannot cover power; the controller's own summary at t=15148 named Power ≈2.94 (critical) yet the second agent was committed to the healthiest lane, so the buffer emptied and integrity began falling at t=15535.

### median survival: misc/seed-e_luna_hi/seed_e_luna_hi/luna_E160S130B50_paused/s204_a1 (outcome win, survival 1.0)

The controller set a clean lane split immediately and held it for the whole episode: A0 ran mixed ore/xeno trips to Z1 for thermal and biofilter (t=2-16038) while A1 ran cryo to Z3 then Z4 for power (t=3-18000), and every one of A0's 19 trips carried four slots (t=0-18000 'A0 SUMMARY cycles=19 slots/trip={4: 19}'). Buffers rose comfortably through the first half, peaking around t=8738 with P=36.0/50, but the power lane then bled steadily as A1's round trip lengthened from 190t legs at Z3 (t=5602-6752) to 370t legs at Z4 (t=11317-12854), so power crossed below 25% at t=13661 and below 10% at t=15972. Mechanically the run was noisy rather than broken: 74 of 488 dispatches used a stale basis (t=0), producing repeated 'slot is empty' deposit failures at t=670, t=704, t=738, t=1409, t=1443 and t=13927, plus an interrupted move at t=4899 and two gathers dispatched over an in-flight gather at t=14556-14587. The controller noticed and named these errors in its own summaries at t=3165 and t=6463, and by t=13225 was explicitly prioritising power as the shortest runway, but its remedy was more A0 biofilter banking (B 38.4->44.2 at t=15135-16038) rather than more power throughput. It closed the gap only in the last stretch by finally sending A0 itself to cryo (t=16039-18000, 'deposit x4 power [P 7.5->18.5]') and then coasted to the horizon with two large advance_ticks calls at t=16612 and t=17612, finishing with integrity 100 but power at 4.9/50 (t=18000).

Notable failure (t=[13661, 15972]): Power, the binding lane, was allowed to slide from 25% of cap at t=13661 to under 10% at t=15972 while A0 kept depositing into biofilter, taking it from 38.4 to 44.2 at t=15135-16038; only at t=16039 was A0 finally redirected to cryo for power. Why: A1's power loop had lengthened to ~1300-1500t per cycle at Z4 (t=11317-12854, t=12855-14167) with 4 deposits per cycle, so single-agent power supply no longer matched power's 0.00984 drain; the fix (a second agent on power) existed and was used at t=16039, but roughly 2400 ticks late, converting a clean margin into a 4.9/50 finish.

