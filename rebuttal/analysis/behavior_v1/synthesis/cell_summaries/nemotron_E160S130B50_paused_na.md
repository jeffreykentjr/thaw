# Cell nemotron|E160S130B50|paused|na

Units read: 1

## Codes (reader; mechanical in parentheses; fraction of units)

| code | reader | mechanical |
|---|---:|---:|
| COORD.convergence | 1.00 | 0.00 |
| COORD.idle_agent | 1.00 | 0.00 |
| ERR.energy_stall | 1.00 | 0.00 |
| ERR.failed_precondition_loop | 1.00 | 0.00 |
| ERR.route_commit_mistake | 1.00 | 0.00 |
| ERR.stale_dispatch | 1.00 | 0.00 |
| META.mechanics_misbelief | 1.00 | 0.00 |
| META.summary_unavailable | 1.00 | 0.00 |
| STRAT.batch1 | 1.00 | 0.00 |
| STRAT.batch4 | 1.00 | 0.00 |
| STRAT.reactive_refill | 1.00 | 0.00 |
| TURN.clock_use_advance | 1.00 | 0.00 |
| TURN.clock_use_wait_for | 1.00 | 0.00 |
| WIN.recovered | 1.00 | 0.00 |

## Rubric verdicts (met / not_met / not_applicable)

| dimension | met | not_met | n/a |
|---|---:|---:|---:|
| R1 | 1 | 0 | 0 |
| R2 | 0 | 1 | 0 |
| R3 | 0 | 1 | 0 |
| R4 | 0 | 0 | 1 |
| R5 | 0 | 1 | 0 |
| R6 | 0 | 1 | 0 |
| R7 | 0 | 0 | 1 |
| R8 | 0 | 0 | 1 |
| R9 | 0 | 1 | 0 |
| R10 | 0 | 1 | 0 |
| R11 | 1 | 0 | 0 |
| R12 | 0 | 0 | 1 |

## Emergent codes

- EMG.route_confusion_misdiagnosis (1): Controller repeatedly misreads an agent's actual in-transit zone/route state, issuing gather/wait commands that fail because the agent is still on a route rather than in a zone.
- EMG.terminal_burst_processing (1): A rapid sequence of process/deposit/advance_ticks cycles at the end of an episode used to catch up a stalled agent's backlog before horizon.

## Instrument concerns (most frequent)

- (1) Both compactions (t=1816, t=2589) produced 'Summary unavailable', removing the model's own account of its plan across two key stretches of t
- (1) The digest truncates R section reasoning to class-change one-liners after early ticks, making it hard to fully verify the controller's state
- (1) outcome field in header says 'outcome=None' despite horizon being reached at t=3661, requiring inference of win from the M section 't=3661 h

## Metric ideas (normalized names, count)

- route_confusion_rate (1)
- energy_stall_duration (1)
- compaction_summary_loss_recovery_gap (1)

## Exemplars

