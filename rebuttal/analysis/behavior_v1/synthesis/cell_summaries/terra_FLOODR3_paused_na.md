# Cell terra|FLOODR3|paused|na

Units read: 1

## Codes (reader; mechanical in parentheses; fraction of units)

| code | reader | mechanical |
|---|---:|---:|
| COORD.role_split_lane | 1.00 | 0.00 |
| ERR.stale_dispatch | 1.00 | 0.00 |
| STRAT.batch4 | 1.00 | 0.00 |
| STRAT.preemptive_refill | 1.00 | 0.00 |
| TURN.act_heavy | 1.00 | 0.00 |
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
| R9 | 1 | 0 | 0 |
| R10 | 0 | 0 | 1 |
| R11 | 1 | 0 | 0 |
| R12 | 0 | 0 | 1 |

## Emergent codes

- EMG.short_horizon_truncated_win (1): episode digest ends and reports horizon reached far below the config's stated horizon, suggesting a truncated/short-run instance rather than a full 18000-tick episode.

## Instrument concerns (most frequent)

- (1) Header fields realized_gap, cv, deposits by 2000/4000/8000/final, and cost_usd are all shown as '?', indicating incomplete instrumentation f
- (1) The episode appears truncated at t=1343 despite the config's stated 18000-tick horizon, and the M section's 'horizon reached (None)' at t=13
- (1) outcome=None in the header is inconsistent with 'horizon reached' phrasing in the M section, leaving the true win/loss status ambiguous from

## Metric ideas (normalized names, count)

- stale_dispatch_rate (1)

## Exemplars

