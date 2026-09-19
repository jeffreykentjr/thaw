# Cell nemotron|E160S130B50|paused|high

Units read: 1 (keeper-cell 0); wins 0/1; mean survival 0.462

## Codes (reader; mechanical in parentheses; fraction of units)

| code | reader | mechanical |
|---|---:|---:|
| COORD.idle_agent | 1.00 | 0.00 |
| COORD.role_split_lane | 1.00 | 0.00 |
| COORD.symmetric | 1.00 | 1.00 |
| DEATH.late_error | 1.00 | 0.00 |
| DEATH.multi_lane_collapse | 1.00 | 1.00 |
| ERR.failed_precondition_any3 | 0.00 | 1.00 |
| ERR.failed_precondition_loop | 1.00 | 0.00 |
| ERR.stale_dispatch | 1.00 | 0.00 |
| LAT.death_spiral | 1.00 | 0.00 |
| META.summary_unavailable | 1.00 | 1.00 |
| STRAT.batch1 | 1.00 | 1.00 |
| STRAT.batch4 | 1.00 | 0.00 |
| STRAT.reactive_refill | 1.00 | 0.00 |
| TURN.act_heavy | 0.00 | 1.00 |
| TURN.clock_use_advance | 0.00 | 1.00 |
| TURN.clock_use_wait_for | 0.00 | 1.00 |
| TURN.observe_heavy | 1.00 | 0.00 |
| WIN.recovered_then_lost | 0.00 | 1.00 |

## Rubric verdicts (met / not_met / not_applicable)

| dimension | met | not_met | n/a |
|---|---:|---:|---:|
| R1 | 0 | 1 | 0 |
| R2 | 0 | 1 | 0 |
| R3 | 0 | 1 | 0 |
| R4 | 0 | 0 | 1 |
| R5 | 0 | 1 | 0 |
| R6 | 0 | 1 | 0 |
| R7 | 0 | 1 | 0 |
| R8 | 0 | 0 | 1 |
| R9 | 0 | 1 | 0 |
| R10 | 0 | 1 | 0 |
| R11 | 0 | 1 | 0 |
| R12 | 0 | 0 | 1 |

## Emergent codes

- EMG.process_range_confusion (1): Repeated failed process calls citing 'out of range' errors indicating a persistent misunderstanding of the process precondition (item quantity vs station capacity) rather than a transient issue.

## Instrument concerns (most frequent)

- (1) All four compaction summaries are unavailable (t=1375, t=3433, t=5521, t=8229), removing any META.plan_explicit or META.mistake_admitted sig
- (1) Provider truncated_output_retry events at t=5521 and t=8229 suggest the model's own reasoning outputs were being cut off near max_output_tok

## Metric ideas (normalized names, count)

- process_failed_precondition_rate (1)
- offline_recovery_duration (1)

## Exemplars

### shortest loss: misc/converse-probe-nem-highv2/converse_probe_nem-highv2/nemotron_E160S130B50_paused/s0_a1 (outcome loss, survival 0.4617222222222222)

The episode opens with both agents batching four-slot gathers on thermal and power lanes (t=2-2699), giving early stability with integrity at 100 through t=7130. Repeated failed_precondition errors on process calls recur across the run (t=3830, t=5519, t=6140, t=7128, t=8260), suggesting a persistent mechanics misunderstanding that never gets corrected across four compactions, all of which return unavailable summaries (t=1375, t=3433, t=5521, t=8229). Power goes offline at t=7430 and recovers only briefly by t=7958, while thermal then goes offline at t=8059 and never recovers, triggering the terminal integrity collapse from 22.9 to 0.0 between t=8230 and t=8311. In the terminal segment the controller is still issuing wait_for and failed process calls (t=8260) as power drops offline a second time at t=8262, producing a multi-lane collapse (thermal, power) at death (t=8311).

Notable failure (t=[8260, 8311]): A0 issues a process call that fails precondition at t=8260 while thermal is offline and power is about to go offline a second time at t=8262, with no successful deposit reaching either lane before death at t=8311. Why: The controller repeatedly misjudges the process precondition (recurring 'out of range' failures at t=3830, t=5519, t=6140, t=7128, t=8260) and never corrects the underlying misunderstanding, so in the terminal window it wastes turns on a failing action instead of securing a deposit, letting both thermal and power lapse together into a fatal multi-lane collapse.

