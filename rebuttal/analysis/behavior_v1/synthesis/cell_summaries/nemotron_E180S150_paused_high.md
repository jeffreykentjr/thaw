# Cell nemotron|E180S150|paused|high

Units read: 1 (keeper-cell 0); wins 0/1; mean survival 0.371

## Codes (reader; mechanical in parentheses; fraction of units)

| code | reader | mechanical |
|---|---:|---:|
| COORD.idle_agent | 1.00 | 0.00 |
| COORD.role_split_lane | 1.00 | 1.00 |
| DEATH.integrity_bleed_slow | 1.00 | 0.00 |
| DEATH.late_error | 1.00 | 0.00 |
| DEATH.multi_lane_collapse | 1.00 | 1.00 |
| ERR.failed_precondition_any3 | 0.00 | 1.00 |
| ERR.failed_precondition_loop | 1.00 | 0.00 |
| ERR.stale_dispatch | 1.00 | 0.00 |
| LAT.death_spiral | 1.00 | 0.00 |
| META.mechanics_misbelief | 1.00 | 0.00 |
| META.summary_unavailable | 1.00 | 1.00 |
| STRAT.batch1 | 1.00 | 1.00 |
| STRAT.reactive_refill | 1.00 | 0.00 |
| TURN.act_heavy | 0.00 | 1.00 |
| TURN.clock_use_advance | 0.00 | 1.00 |
| TURN.clock_use_wait_for | 1.00 | 1.00 |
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

- EMG.terminal_deadlock_dance (1): in the closing ticks both agents alternate short wait_for calls chasing a slowly-arriving process/deposit while a lane silently expires

## Instrument concerns (most frequent)

- (1) All three compaction summaries are unavailable (t=2130, t=3904, t=6143), preventing verification of the model's stated plan/lane assignments
- (1) Provider truncated_output_retry events at t=6143 and t=6146 suggest inference-side truncation near the terminal segment may have degraded de
- (1) R section reasoning is heavily elided (middle-elided, flag/class abridged), so some causal reasoning behind the repeated failed_precondition

## Metric ideas (normalized names, count)

- failed_precondition_recurrence_rate (1)
- post_offline_recovery_latency (1)

## Exemplars

### shortest loss: misc/converse-probe-nem-highv2/converse_probe_nem-highv2/nemotron_E180S150_paused/s0_a1 (outcome loss, survival 0.3711111111111111)

The run began with both buffers draining steadily from t=1, and A0 established a power-focused cryo loop while A1 ran a slower thermal loop, but by t=3904 power had fallen below 10% and thermal was similarly critical. Recurring failed_precondition errors at t=1110, t=3936, and t=5290 show the controller repeatedly misjudging process preconditions on the same station, wasting turns while lanes kept draining. Power first went offline at t=5816 and briefly recovered at t=6144, but by t=6424 power went offline again and biofilter followed at t=6448, driving integrity from 100 to 63.8 over t=5816-6143 and then to 0 over t=6424-6680. In the terminal segment a stale arrival-bet dispatch at t=6145 and a cascade of short wait_for polls (t=6414-6552) failed to close the gap before thermal itself went offline at t=6680, producing the final multi-lane collapse and death at t=6680.

Notable failure (t=[6424, 6680]): power reoffline at t=6424, biofilter offline at t=6448 (briefly recovering at t=6552), and thermal offline at t=6680, causing integrity to collapse from 63.8 to 0 and killing the run. Why: the controller's late-stage moves relied on slow wait_for polling and a stale dispatch (t=6145) rather than pre-positioning deposits, so no lane was refilled fast enough to outrun the compounding drain once the first offline interval occurred.

