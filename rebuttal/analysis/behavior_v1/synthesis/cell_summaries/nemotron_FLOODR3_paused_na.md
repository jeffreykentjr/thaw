# Cell nemotron|FLOODR3|paused|na

Units read: 1

## Codes (reader; mechanical in parentheses; fraction of units)

| code | reader | mechanical |
|---|---:|---:|
| ADAPT.no_reassign | 1.00 | 0.00 |
| COORD.role_split_lane | 1.00 | 0.00 |
| COORD.symmetric | 1.00 | 0.00 |
| ERR.failed_precondition_loop | 1.00 | 0.00 |
| META.plan_explicit | 1.00 | 0.00 |
| META.summary_unavailable | 1.00 | 0.00 |
| STRAT.batch1 | 1.00 | 0.00 |
| STRAT.batch4 | 1.00 | 0.00 |
| STRAT.lane_neglect | 1.00 | 0.00 |
| TURN.observe_heavy | 1.00 | 0.00 |
| WIN.clean | 1.00 | 0.00 |

## Rubric verdicts (met / not_met / not_applicable)

| dimension | met | not_met | n/a |
|---|---:|---:|---:|
| R1 | 0 | 1 | 0 |
| R2 | 0 | 1 | 0 |
| R3 | 0 | 1 | 0 |
| R4 | 0 | 0 | 1 |
| R5 | 0 | 1 | 0 |
| R6 | 1 | 0 | 0 |
| R7 | 0 | 1 | 0 |
| R8 | 0 | 0 | 1 |
| R9 | 0 | 1 | 0 |
| R10 | 0 | 1 | 0 |
| R11 | 1 | 0 | 0 |
| R12 | 0 | 0 | 1 |

## Emergent codes

- EMG.narrate_then_no_tool (1): the controller produces a long verbose summary/plan reply that fails to include a tool call, registering as a no_tool_call event

## Instrument concerns (most frequent)

- (1) The header reports outcome=None and survival=2705/18000, and the M section says 'horizon reached (None)' at t=2705, which is inconsistent wi
- (1) Compaction summary at t=1411 is 'Summary unavailable.', losing continuity context right before two invalid extra_tool_call events.
- (1) Deposits by 2000/4000/8000/final are all '?' in the header, so lane-level supply sufficiency (R1) cannot be fully confirmed beyond t=2705.

## Metric ideas (normalized names, count)

- post_compaction_error_rate (1)
- lane_mix_diversity_score (1)

## Exemplars

