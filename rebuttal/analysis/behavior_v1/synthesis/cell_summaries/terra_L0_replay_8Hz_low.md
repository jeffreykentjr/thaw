# Cell terra|L0|replay_8Hz|low

Units read: 2 (keeper-cell 2); wins 0/2; mean survival 0.636

## Codes (reader; mechanical in parentheses; fraction of units)

| code | reader | mechanical |
|---|---:|---:|
| ADAPT.node_reassign_prompt | 0.50 | 0.00 |
| COORD.idle_agent | 0.50 | 1.00 |
| COORD.role_split_lane | 1.00 | 0.50 |
| DEATH.integrity_bleed_slow | 0.50 | 0.00 |
| DEATH.late_error | 1.00 | 0.00 |
| DEATH.multi_lane_collapse | 0.50 | 0.00 |
| DEATH.single_lane_starvation | 0.50 | 1.00 |
| ERR.failed_precondition_any3 | 0.00 | 1.00 |
| ERR.interrupt_inflight | 0.50 | 0.50 |
| ERR.route_commit_mistake | 1.00 | 0.00 |
| ERR.slot_misread | 1.00 | 0.00 |
| ERR.stale_dispatch | 1.00 | 1.00 |
| LAT.command_starvation | 1.00 | 0.00 |
| LAT.idle_while_deliberating | 1.00 | 1.00 |
| META.mechanics_misbelief | 0.50 | 0.00 |
| META.mistake_admitted | 1.00 | 0.00 |
| META.plan_explicit | 1.00 | 0.00 |
| META.state_error | 0.50 | 0.00 |
| STRAT.batch1 | 0.50 | 0.00 |
| STRAT.batch4 | 1.00 | 1.00 |
| STRAT.lane_neglect | 0.50 | 0.00 |
| STRAT.multi_lane_trip | 1.00 | 0.00 |
| STRAT.reactive_refill | 1.00 | 0.00 |
| STRAT.single_lane_cycling | 0.50 | 0.00 |
| TURN.act_heavy | 1.00 | 1.00 |
| WIN.recovered_then_lost | 0.00 | 1.00 |

## Rubric verdicts (met / not_met / not_applicable)

| dimension | met | not_met | n/a |
|---|---:|---:|---:|
| R1 | 0 | 2 | 0 |
| R2 | 1 | 1 | 0 |
| R3 | 0 | 2 | 0 |
| R4 | 2 | 0 | 0 |
| R5 | 0 | 2 | 0 |
| R6 | 2 | 0 | 0 |
| R7 | 0 | 2 | 0 |
| R8 | 0 | 0 | 2 |
| R9 | 1 | 1 | 0 |
| R10 | 2 | 0 | 0 |
| R11 | 0 | 2 | 0 |
| R12 | 0 | 0 | 2 |

## Emergent codes

- EMG.deposit_only_cycle (1): A cycle whose entire yield is processing and depositing inventory carried over from a prior trip, with no gather of its own.
- EMG.serialized_single_slot_gather (1): Controller spends one dispatch turn per gathered slot instead of one dispatch per full-batch trip, so each unit of raw material costs a full latency gap.
- EMG.late_lane_underservice_after_recovery (1): After closing an offline interval the lane is refilled only to a fraction of one loop's drain, so it goes offline again almost immediately.
- EMG.serial_single_command_pipeline (1): Controller issues exactly one tool call per turn and never queues, so each agent's next micro-step waits a full latency gap, turning a ~50t loop into a ~300t cycle.
- EMG.throughput_below_drain (1): Per-cycle deposit volume covers less than the lane drain over the cycle duration, so every lane trends monotonically down from t=0 despite error-free logistics.

## Instrument concerns (most frequent)

- (1) Replay arm at realized_gap=15.06 with cv=0.49 means every one of the 91 turns advanced the world ~13-19 ticks (E.1), so a large share of the
- (1) 59/87 dispatches carried a STALE basis (E.2, basis age p50=28 max=104), so the observation surface itself guaranteed most commands were issu
- (1) The digest's own note that 'processing outputs have sometimes relocated to the lowest empty slot' (S.1, t=1222) suggests output-slot placeme
- (1) The t=640 INTERRUPT arose because a dispatch landed mid-move at 15-tick granularity; interruption semantics under latency may penalize any r
- (1) Cycle-table idle thresholds (3t of loop 50t) are much shorter than the realized gap, so idle fractions are inflated by construction in this 
- (1) Replay arm with one tool call per decision turn: latency_advanced_ticks p50=11 max=24 over 185 turns means each of ~14 micro-steps per cycle
- (1) 125/180 dispatches carried a STALE basis with p50 age 28, so most observations the model reasoned from were already out of date at dispatch;
- (1) The t=2207 compaction summary reports 'integrity 100' at checkpoint_tick=2144 while the M line shows integrity first < 100 at t=2207; the su

## Metric ideas (normalized names, count)

- dispatches_per_gathered_slot (1)
- critical_lane_dispatch_share (1)
- offline_interval_command_gap_max (1)
- stale_failure_rate (1)
- dispatch_gap_to_loop_slack_ratio (1)
- lane_buffer_monotone_decline_slope (1)
- far_node_switch_runway_cost (1)
- stale_basis_failure_conversion_rate (1)

## Exemplars

### shortest loss: misc/seed-laf/seed_laf/terra_L0_replay_f3/s201_a1 (outcome loss, survival 0.445)

The controller opened with a clean role split and full four-slot batches on both agents (t=29-423, A0 to Z1 ore for thermal and A1 to Z3 cryo for power), but each slot was gathered with its own dispatch turn, so at a realized gap of ~15 ticks the two agents sat idle 74.5 and 76.4 percent of the episode (t=0-1335 summaries). Power, the fastest-draining lane at 0.0394/tick, was then left alone while A1 spent t=424-623 gathering xenoflora for biofilter and A0 ran ore for thermal, so power fell below 10 percent by t=700 and only received a two-slot top-up at t=732-914 (P 3.2->7.6). A1's t=624-1011 cycle was aborted with no gather after a mid-transit retarget (t=640 INTERRUPT A1 move_to retargeted while moving), costing the one trip that could have refilled power, which went offline at t=1100 and drove integrity from 100 to 3.4 by t=1254. Recovery was attempted with single-slot cryo trips (t=1012-1265 gather x1, t=1266-1335 gather x1) and was undone by a stale, wrong-slot deposit at t=1152 that interrupted the in-flight process, leaving a 77-tick command gap to t=1229; power came back online only briefly at t=1254 before dying again at t=1335. The compaction summary at t=1222 diagnosed the mechanics correctly (output slot relocation, latency interrupting in-flight work) but arrived too late, after integrity had already fallen to 3.4.

Notable failure (t=[1134, 1229]): With power at 0.00 and integrity bleeding, A1 processed cryo at t=1134 and then, on a stale basis 17 ticks old, issued deposit(slot=0) at t=1152 which failed ('target does not accept this item type', raw cryo still in slot 0) and interrupted the in-flight process; no further command reached either agent until t=1229. Why: The only unit that could restore power was destroyed by a slot misread on a stale observation, and the resulting 77-tick command gap during an active offline interval consumed the remaining integrity (t=1100-1254 integrity 100.0->3.4).

