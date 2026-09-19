# Cell luna|THAW|f3|na

Units read: 1

## Codes (reader; mechanical in parentheses; fraction of units)

| code | reader | mechanical |
|---|---:|---:|
| ADAPT.no_reassign | 1.00 | 0.00 |
| COORD.role_split_lane | 1.00 | 0.00 |
| ERR.interrupt_inflight | 1.00 | 0.00 |
| ERR.route_commit_mistake | 1.00 | 0.00 |
| ERR.stale_dispatch | 1.00 | 0.00 |
| META.mistake_admitted | 1.00 | 0.00 |
| META.plan_explicit | 1.00 | 0.00 |
| STRAT.batch4 | 1.00 | 0.00 |
| STRAT.reactive_refill | 1.00 | 0.00 |
| STRAT.single_lane_cycling | 1.00 | 0.00 |
| TURN.observe_heavy | 1.00 | 0.00 |
| TURN.observe_loop | 1.00 | 0.00 |

## Rubric verdicts (met / not_met / not_applicable)

| dimension | met | not_met | n/a |
|---|---:|---:|---:|
| R1 | 1 | 0 | 0 |
| R2 | 1 | 0 | 0 |
| R3 | 0 | 1 | 0 |
| R4 | 0 | 0 | 1 |
| R5 | 0 | 1 | 0 |
| R6 | 1 | 0 | 0 |
| R7 | 0 | 1 | 0 |
| R8 | 0 | 1 | 0 |
| R9 | 0 | 1 | 0 |
| R10 | 1 | 0 | 0 |
| R11 | 1 | 0 | 0 |
| R12 | 0 | 0 | 1 |

## Emergent codes

- EMG.midway_terminal_no_offline (1): Episode ends before horizon with survival percentage reported but all three buffers remain above zero and integrity at 100 with no offline interval recorded.

## Instrument concerns (most frequent)

- (1) outcome field is None and terminal_tick/killing_lane cannot be confirmed from M-section death line; the episode may have been cut short by a
- (1) deposits by 2000/4000/8000/final are all '?' in the header, limiting quantitative cross-checks
- (1) realized_gap and cv fields are '?' in the header, preventing LAT-family code evaluation

## Metric ideas (normalized names, count)

- interrupt_density_terminal_window (1)
- stale_dispatch_rate (1)

## Exemplars

