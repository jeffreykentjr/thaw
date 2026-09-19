# Cell terra|L1|paused|low

Units read: 2 (keeper-cell 0); wins 2/2; mean survival 1.000

## Codes (reader; mechanical in parentheses; fraction of units)

| code | reader | mechanical |
|---|---:|---:|
| COORD.idle_agent | 0.00 | 1.00 |
| COORD.role_split_lane | 1.00 | 1.00 |
| ERR.interrupt_inflight | 1.00 | 0.00 |
| ERR.route_commit_mistake | 1.00 | 0.00 |
| META.mistake_admitted | 1.00 | 0.00 |
| META.plan_explicit | 1.00 | 0.00 |
| STRAT.batch4 | 1.00 | 1.00 |
| STRAT.reactive_refill | 1.00 | 0.00 |
| STRAT.stationary_coast | 1.00 | 0.00 |
| TURN.act_heavy | 1.00 | 1.00 |
| TURN.clock_use_advance | 1.00 | 1.00 |
| TURN.clock_use_wait_for | 1.00 | 1.00 |
| WIN.clean | 0.00 | 1.00 |

## Rubric verdicts (met / not_met / not_applicable)

| dimension | met | not_met | n/a |
|---|---:|---:|---:|
| R1 | 2 | 0 | 0 |
| R2 | 2 | 0 | 0 |
| R3 | 2 | 0 | 0 |
| R4 | 0 | 2 | 0 |
| R5 | 0 | 2 | 0 |
| R6 | 2 | 0 | 0 |
| R7 | 2 | 0 | 0 |
| R8 | 0 | 0 | 2 |
| R9 | 0 | 2 | 0 |
| R10 | 2 | 0 | 0 |
| R11 | 2 | 0 | 0 |
| R12 | 0 | 0 | 2 |

## Emergent codes

- EMG.node_husbandry (2): controller deliberately withholds gathering from a depleted node to let it regenerate, explicitly deferring the lane's collection cycle.

## Instrument concerns (most frequent)

- (2) E.1 reports 32/386 dispatch turns flagged STALE-basis, but no individual STALE-flagged E lines are itemized beyond the aggregate count, so p
- (2) The A1.C3 cycle line has an unresolved '?t' duration for the Z0>Z3 leg, indicating a possible digest truncation/formatting gap for the abort
- (2) The E.24 tool_error at t=13794 (advance_ticks with empty inventory/zero station occupancy) suggests a benign no-op failure rather than a mec

## Metric ideas (normalized names, count)

- node_recovery_deferral_count (2)
- coast_to_horizon_margin (2)

## Exemplars

### win: misc/compaction-probe-120k-v1/compaction_probe_120k_v0_aborted/terra_L1_paused/s0_a1 (outcome win, survival 1.0)

The episode is a clean paused-arm win with both lanes owned by a single agent each: A0 ran Z0<->Z1 four-slot thermal/biofilter loops (t=2-731 through t=13063-18000) while A1 ran Z0<->Z3/Z4 power loops (t=3-574 through t=14795-18000). A single interrupt-and-reroute mistake at t=1066 cost A1 a long detour, which the model itself admitted in the compaction summary at t=1366 ('Important mistake: after returning to Z0 with full crystals, I accidentally sent Agent 1 toward Z3 instead of processing'). Node depletion events recur across the mid-episode (t=7038, t=8910, t=11069, t=11085, t=11822) and the controller responds by deliberately resting agents to let nodes regenerate rather than forcing partial gathers, as stated at t=9617 and t=12224. By t=15335 buffers were judged sufficient to coast to the horizon without further dispatches, and the controller advanced in large chunks (t=15336, t=16336, t=17336) to reach t=18000 with integrity still at 100.

Notable failure (t=[1066, 1590]): A1's move_to was retargeted mid-flight at t=1066 (INTERRUPT), forcing the agent to complete an unwanted Z3 round trip while carrying a full crystal load instead of processing at Z0. Why: The controller issued a dispatch before confirming A1 had arrived/was ready to process, and committed-route mechanics meant the erroneous redirection could not be cancelled, costing extra travel time and delaying the power deposit.

