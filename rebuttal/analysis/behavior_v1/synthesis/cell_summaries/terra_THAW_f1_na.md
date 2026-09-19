# Cell terra|THAW|f1|na

Units read: 1

## Codes (reader; mechanical in parentheses; fraction of units)

| code | reader | mechanical |
|---|---:|---:|
| COORD.role_split_lane | 1.00 | 0.00 |
| META.plan_explicit | 1.00 | 0.00 |
| STRAT.batch4 | 1.00 | 0.00 |
| STRAT.lane_neglect | 1.00 | 0.00 |
| TURN.get_rules_as_clock | 1.00 | 0.00 |
| TURN.observe_heavy | 1.00 | 0.00 |
| TURN.observe_loop | 1.00 | 0.00 |
| WIN.clean | 1.00 | 0.00 |

## Rubric verdicts (met / not_met / not_applicable)

| dimension | met | not_met | n/a |
|---|---:|---:|---:|
| R1 | 0 | 0 | 1 |
| R2 | 1 | 0 | 0 |
| R3 | 0 | 1 | 0 |
| R4 | 0 | 0 | 1 |
| R5 | 0 | 1 | 0 |
| R6 | 1 | 0 | 0 |
| R7 | 0 | 1 | 0 |
| R8 | 0 | 0 | 1 |
| R9 | 1 | 0 | 0 |
| R10 | 1 | 0 | 0 |
| R11 | 1 | 0 | 0 |
| R12 | 0 | 0 | 1 |

## Emergent codes

- EMG.observe_during_transit (1): Controller repeatedly issues observe() calls while an agent's move_to or gather is still in flight, apparently to advance simulated time rather than to gather new information.

## Instrument concerns (most frequent)

- (1) Header lists outcome=None and realized_gap=? cv=? and cost_usd=? as unresolved placeholders, suggesting incomplete data capture.
- (1) The M section's final line 'horizon reached (None)' at t=323 conflicts with the stated 18000-tick horizon, indicating the digest was truncat
- (1) Deposits-by-checkpoint fields in the header are all '?' rather than actual numbers, limiting supply-sufficiency (R1) analysis.

## Metric ideas (normalized names, count)

- observe_to_dispatch_ratio (1)
- lane_coverage_lag (1)

## Exemplars

