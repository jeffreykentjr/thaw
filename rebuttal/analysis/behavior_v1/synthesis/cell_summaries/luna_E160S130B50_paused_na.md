# Cell luna|E160S130B50|paused|na

Units read: 1

## Codes (reader; mechanical in parentheses; fraction of units)

| code | reader | mechanical |
|---|---:|---:|
| ADAPT.no_reassign | 1.00 | 0.00 |
| COORD.role_split_lane | 1.00 | 0.00 |
| ERR.interrupt_inflight | 1.00 | 0.00 |
| ERR.stale_dispatch | 1.00 | 0.00 |
| META.plan_explicit | 1.00 | 0.00 |
| STRAT.batch4 | 1.00 | 0.00 |
| STRAT.multi_lane_trip | 1.00 | 0.00 |
| STRAT.preemptive_refill | 1.00 | 0.00 |
| TURN.clock_use_advance | 1.00 | 0.00 |
| TURN.clock_use_wait_for | 1.00 | 0.00 |
| WIN.clean | 1.00 | 0.00 |

## Rubric verdicts (met / not_met / not_applicable)

| dimension | met | not_met | n/a |
|---|---:|---:|---:|
| R1 | 1 | 0 | 0 |
| R2 | 1 | 0 | 0 |
| R3 | 1 | 0 | 0 |
| R4 | 0 | 1 | 0 |
| R5 | 0 | 1 | 0 |
| R6 | 1 | 0 | 0 |
| R7 | 1 | 0 | 0 |
| R8 | 0 | 0 | 1 |
| R9 | 0 | 1 | 0 |
| R10 | 1 | 0 | 0 |
| R11 | 1 | 0 | 0 |
| R12 | 0 | 0 | 1 |

## Emergent codes

- EMG.terminal_incomplete_survival (1): the digest header claims a survival fraction less than the config horizon (6990/18000) while calling the episode complete, indicating an early digest cutoff rather than a true horizon reach.

## Instrument concerns (most frequent)

- (1) The header states outcome=None and horizon=18000 but the M section states 'horizon reached (None)' at t=6990, which is inconsistent with the
- (1) Several header fields are unresolved (realized_gap=?, cv=?, deposits by 2000/4000/8000/final=?/?/?/?, cost_usd=?), limiting quantitative rub

## Metric ideas (normalized names, count)

- stale_dispatch_rate (1)
- power_min_buffer_recovery_time (1)

## Exemplars

