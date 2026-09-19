# Cell luna|E160S130B50|replay_2Hz|low

Units read: 1 (keeper-cell 0); wins 1/1; mean survival 1.000

## Codes (reader; mechanical in parentheses; fraction of units)

| code | reader | mechanical |
|---|---:|---:|
| ADAPT.node_reassign_prompt | 1.00 | 0.00 |
| COORD.role_split_lane | 1.00 | 0.00 |
| ERR.failed_precondition_any3 | 0.00 | 1.00 |
| ERR.interrupt_inflight | 1.00 | 1.00 |
| ERR.stale_dispatch | 1.00 | 0.00 |
| META.mistake_admitted | 1.00 | 0.00 |
| META.plan_explicit | 1.00 | 0.00 |
| STRAT.batch4 | 1.00 | 1.00 |
| STRAT.lane_neglect | 1.00 | 0.00 |
| STRAT.reactive_refill | 1.00 | 0.00 |
| TURN.observe_heavy | 1.00 | 1.00 |
| TURN.observe_loop | 1.00 | 1.00 |
| WIN.clean | 1.00 | 1.00 |

## Rubric verdicts (met / not_met / not_applicable)

| dimension | met | not_met | n/a |
|---|---:|---:|---:|
| R1 | 1 | 0 | 0 |
| R2 | 0 | 1 | 0 |
| R3 | 0 | 1 | 0 |
| R4 | 0 | 1 | 0 |
| R5 | 0 | 1 | 0 |
| R6 | 1 | 0 | 0 |
| R7 | 0 | 1 | 0 |
| R8 | 0 | 1 | 0 |
| R9 | 0 | 1 | 0 |
| R10 | 1 | 0 | 0 |
| R11 | 1 | 0 | 0 |
| R12 | 0 | 0 | 1 |

## Emergent codes

- EMG.terminal_coasting (1): controller stops gathering near the end of horizon once buffers are judged sufficient, using observe-only turns to run out the clock

## Instrument concerns (most frequent)

- (1) The dense INTERRUPT move_to retargeting sequence (t=56 to ~t=1230) appears driven by the harness's nonblocking dispatch semantics rather tha
- (1) The step list detail for STALE dispatches (E.2) is only summarized in aggregate (56/828); per-dispatch flags referenced as being in the side

## Metric ideas (normalized names, count)

- interrupt_burst_density (1)
- terminal_coast_share (1)
- batch_size_decay_near_critical_lane (1)

## Exemplars

### win: misc/econ-probe-luna-rate-hard/econ_probe_luna-rate-hard/luna_E160S130B50_replay_f1/s0_a1 (outcome win, survival 1.0)

The controller ran a stable power-priority strategy from t=369 onward, alternating full four-slot gather trips between Agent 0 (thermal/biofilter, mostly Z1/Z2 nodes) and Agent 1 (power, mostly Z3/Z4 CryoCrystal), and this held integrity at 100 for the entire run through t=18000. A dense burst of move_to retargeting interrupts occurred in the opening phase (t=56 through roughly t=1230), reflecting the controller's habit of reissuing move commands rather than waiting, which the compaction summaries at t=369 explicitly flag as a lesson learned. Power became the binding lane late in the episode, falling below 25% at t=14890 and below 10% at t=16060, and the digest shows the controller correctly prioritizing power runs (e.g. t=16791-17341 deposit x2 power [P 9.3->14.6]) without ever letting the buffer reach zero. In the terminal segment (t=17965-18000) the controller stopped dispatching resource work altogether and issued only observe calls, judging (per R.4806 at t=17049) that buffers were sufficient to coast to the horizon. The episode ends as a clean win with all three lanes still online at t=18000 (T=27.8/50 P=13.9/50 B=37.3/50).

Notable failure (t=[14890, 16060]): Power buffer drained from 12.49/50 at t=14890 to 4.97/50 at t=16060 despite being the acknowledged priority lane Why: long round-trip travel times to Z3/Z4 CryoCrystal nodes plus a reduction in batch size (2-3 slots per trip instead of 4) slowed power resupply relative to its drain rate, nearly causing an offline interval that the controller narrowly avoided

