# Cell terra|L0|paused|low

Units read: 2 (keeper-cell 2); wins 2/2; mean survival 1.000

## Codes (reader; mechanical in parentheses; fraction of units)

| code | reader | mechanical |
|---|---:|---:|
| ADAPT.node_reassign_prompt | 1.00 | 0.00 |
| COORD.idle_agent | 1.00 | 1.00 |
| COORD.role_split_lane | 1.00 | 1.00 |
| ERR.energy_stall | 0.50 | 0.50 |
| ERR.failed_precondition_any3 | 0.00 | 1.00 |
| ERR.interrupt_inflight | 0.50 | 0.50 |
| ERR.slot_misread | 1.00 | 0.00 |
| ERR.stale_dispatch | 1.00 | 1.00 |
| LAT.idle_while_deliberating | 0.00 | 1.00 |
| META.mechanics_misbelief | 0.50 | 0.00 |
| META.mistake_admitted | 0.50 | 0.00 |
| META.plan_explicit | 1.00 | 0.00 |
| META.summary_capped | 0.00 | 0.50 |
| STRAT.batch1 | 0.50 | 0.00 |
| STRAT.batch4 | 1.00 | 1.00 |
| STRAT.multi_lane_trip | 0.50 | 0.00 |
| STRAT.preemptive_refill | 1.00 | 0.00 |
| STRAT.single_lane_cycling | 1.00 | 0.00 |
| STRAT.stationary_coast | 1.00 | 0.00 |
| TURN.act_heavy | 1.00 | 1.00 |
| TURN.clock_use_advance | 1.00 | 1.00 |
| TURN.clock_use_wait_for | 1.00 | 1.00 |
| WIN.clean | 1.00 | 1.00 |

## Rubric verdicts (met / not_met / not_applicable)

| dimension | met | not_met | n/a |
|---|---:|---:|---:|
| R1 | 2 | 0 | 0 |
| R2 | 1 | 1 | 0 |
| R3 | 2 | 0 | 0 |
| R4 | 2 | 0 | 0 |
| R5 | 1 | 1 | 0 |
| R6 | 2 | 0 | 0 |
| R7 | 0 | 0 | 2 |
| R8 | 1 | 0 | 1 |
| R9 | 2 | 0 | 0 |
| R10 | 2 | 0 | 0 |
| R11 | 2 | 0 | 0 |
| R12 | 0 | 0 | 2 |

## Emergent codes

- EMG.buffer_stockpile_then_coast (1): Controller front-loads dense cycling to bank all lanes well above need, then deliberately stops dispatching and burns the remaining horizon with a single long clock advance.
- EMG.energy_budget_reasoning (1): Compaction summaries compute per-leg energy costs and set explicit departure-energy thresholds before dispatching a trip.
- EMG.node_regen_pacing (1): Controller deliberately inserts long idle/advance waits between trips to let depleted resource nodes regenerate, treating node stock rather than buffer level as the pacing constraint.
- EMG.lane_quality_route_switch (1): Agent switches source zone for the same lane based on observed node quality/stock (yield per slot) rather than lane criticality.
- EMG.terminal_horizon_coast (1): Once buffer runway exceeds the remaining horizon, the controller stops working entirely and burns the remaining ticks with a single long advance.

## Instrument concerns (most frequent)

- (1) compaction #5 at t=835 has summary=CAPPED (2967 chars kept), so part of the model's state at that checkpoint is not observable in the digest
- (1) The step list is moved to a sidecar (digest_version=1.1 ... step list moved to sidecar), so per-dispatch STALE flags and exact in-flight ove
- (1) In the paused arm wait_for and advance_ticks are the only way to pass time, so the large clock-turn count (192) and the 789-tick terminal ad
- (1) Agent idle percentages are computed against a 3t threshold of a 50t loop; with tick_compression=12.0 this may overstate idleness relative to
- (1) The STALE flag counts in E.1 arise from dispatching against an observation basis a few ticks old; in a paused arm this is a harness bookkeep
- (1) Idle fractions of 41.5% and 36.3% are computed against a 50-tick loop threshold while the controller was deliberately pacing to node regener
- (1) level0_6x_fast with tick_compression=12.0 and horizon 3000 is not the 18000-tick L0 config the rubric tabulates, so R12 and the L0 DP roofli

## Metric ideas (normalized names, count)

- stale_basis_failure_rate (2)
- post_stockpile_idle_share (1)
- departure_energy_margin (1)
- aborted_trip_dispatch_waste (1)
- node_stock_limited_batch_share (1)
- terminal_coast_runway_ratio (1)

## Exemplars

### win: misc/seed-laf/seed_laf/terra_L0_paused/s201_a1 (outcome win, survival 1.0)

The controller established a clean lane split almost immediately: A0 ran thermal ore and biofilter flora out of Z1/Z2 while A1 ran the power lane from Z3 then Z4, with four-slot batches on 10 of 13 A0 cycles and 11 of 13 A1 cycles (t=2-77, t=153-226). Buffers were banked far above need by mid-episode (t=1114 40% T=59.3/100 P=77.2/100 B=45.7/100 I=100.0), after which the controller deliberately stopped working: dispatch bins are empty at t=1200-1500, t=1800-2100 and t=2400-3000, and A0 closed the episode with a single advance_ticks(ticks=789) at t=2211. Mechanics errors were few but concentrated in slot/timing handling: two empty-slot deposit failures at t=57 and t=64 (the latter also an INTERRUPT of an in-flight process), a third at t=867, and two energy-exhausted process attempts at t=376 and t=395 after A0 returned nearly drained from Z1. Node depletion was handled: node 7 hit 0.0 at t=548 and A0's next thermal trip used Z2 node 9 at t=708-803, and the six compactions all produced readable summaries that restated the lane roles (t=835 "Agent1's dedicated role is power Z4 lane."). The episode ends as a clean win at t=3000 with integrity never below 100 and every lane still positive (T=14.0, P=14.9, B=31.9).

Notable failure (t=[57, 64]): Two consecutive deposit dispatches on A1 targeted empty slots and failed_precondition, the second issued while a process was still in flight (INTERRUPT, est end t=65), on a stale basis from t=52 that showed the process still running. Why: The controller bet on where the processed output would land instead of reading inventory after completion; in a paused arm this cost only turns, but the same pattern under a running clock would consume simulated time and interrupt productive work.

