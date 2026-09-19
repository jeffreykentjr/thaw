# Cell nemotron|E133B50|paused|na

Units read: 1

## Codes (reader; mechanical in parentheses; fraction of units)

| code | reader | mechanical |
|---|---:|---:|
| COORD.idle_agent | 1.00 | 0.00 |
| COORD.role_split_stage | 1.00 | 0.00 |
| ERR.failed_precondition_loop | 1.00 | 0.00 |
| ERR.stale_dispatch | 1.00 | 0.00 |
| META.plan_explicit | 1.00 | 0.00 |
| META.summary_unavailable | 1.00 | 0.00 |
| STRAT.bank_to_max | 1.00 | 0.00 |
| STRAT.batch1 | 1.00 | 0.00 |
| TURN.clock_use_wait_for | 1.00 | 0.00 |

## Rubric verdicts (met / not_met / not_applicable)

| dimension | met | not_met | n/a |
|---|---:|---:|---:|
| R1 | 0 | 0 | 1 |
| R2 | 0 | 1 | 0 |
| R3 | 0 | 1 | 0 |
| R4 | 1 | 0 | 0 |
| R5 | 0 | 1 | 0 |
| R6 | 0 | 1 | 0 |
| R7 | 0 | 0 | 1 |
| R8 | 0 | 0 | 1 |
| R9 | 0 | 1 | 0 |
| R10 | 0 | 1 | 0 |
| R11 | 0 | 1 | 0 |
| R12 | 0 | 0 | 1 |

## Emergent codes

- EMG.no_horizon_no_death_truncation (1): the episode digest ends at a tick far short of the config horizon with no lane offline and no integrity loss, implying an external truncation rather than a mechanics death.
- EMG.route_mismatch_process_fail (1): repeated process attempts fail because the agent is not physically at the outpost station (zone 3 instead of zone 0), a recurring route/state mismatch rather than a single mistake.

## Instrument concerns (most frequent)

- (1) Both compaction summaries are 'Summary unavailable.' (t=1881, t=3366), removing any META-level insight into the model's stated plan at those
- (1) The header reports outcome=None and survival=5616/18000, but no M or E line records an integrity-zero or lane-offline death, suggesting the 
- (1) Fields such as deposits by 2000/4000/8000/final, realized_gap, and cv are all '?' in the header, limiting quantitative rubric scoring (e.g.,

## Metric ideas (normalized names, count)

- process_location_error_rate (1)
- post_compaction_idle_delta (1)

## Exemplars

