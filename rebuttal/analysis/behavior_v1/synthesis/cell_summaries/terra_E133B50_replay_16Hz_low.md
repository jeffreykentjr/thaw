# Cell terra|E133B50|replay_16Hz|low

Units read: 1 (keeper-cell 0); wins 1/1; mean survival 1.000

## Codes (reader; mechanical in parentheses; fraction of units)

| code | reader | mechanical |
|---|---:|---:|
| ADAPT.node_reassign_prompt | 1.00 | 0.00 |
| COORD.idle_agent | 0.00 | 1.00 |
| COORD.role_split_lane | 1.00 | 1.00 |
| ERR.failed_precondition_any3 | 0.00 | 1.00 |
| ERR.slot_misread | 1.00 | 0.00 |
| ERR.stale_dispatch | 1.00 | 1.00 |
| META.mistake_admitted | 1.00 | 0.00 |
| META.plan_explicit | 1.00 | 0.00 |
| STRAT.batch4 | 1.00 | 1.00 |
| STRAT.reactive_refill | 1.00 | 0.00 |
| TURN.observe_heavy | 0.00 | 1.00 |
| TURN.observe_loop | 1.00 | 1.00 |
| WIN.clean | 1.00 | 1.00 |

## Rubric verdicts (met / not_met / not_applicable)

| dimension | met | not_met | n/a |
|---|---:|---:|---:|
| R1 | 1 | 0 | 0 |
| R2 | 1 | 0 | 0 |
| R3 | 0 | 1 | 0 |
| R4 | 0 | 1 | 0 |
| R5 | 0 | 1 | 0 |
| R6 | 1 | 0 | 0 |
| R7 | 0 | 1 | 0 |
| R8 | 0 | 0 | 1 |
| R9 | 0 | 1 | 0 |
| R10 | 1 | 0 | 0 |
| R11 | 1 | 0 | 0 |
| R12 | 0 | 0 | 1 |

## Emergent codes

- EMG.terminal_stall_observe (1): controller ends the episode with a run of pure observe turns after buffers are stable and no further action is needed

## Instrument concerns (most frequent)

- (1) The step list (X) was moved to a sidecar and not included in this digest, so per-dispatch STALE flags referenced in E.2 could not be individ
- (1) The terminal segment shows ten consecutive pure observe turns (t=17821-17991) with no corresponding dispatch, which may reflect the harness 

## Metric ideas (normalized names, count)

- stale_dispatch_rate (1)
- power_runway_min_ratio (1)

## Exemplars

### win: misc/econ-probe-s3-terra/econ_probe_s3-terra/terra_E133B50_replay_f4/s0_a1 (outcome win, survival 1.0)

The episode ran a stable two-lane division for the full horizon: agent 0 served power via Z3/Z4 cryo crystal (t=95-16387) and agent 1 served thermal/biofilter via Z1 ore/xeno (t=110-18000), each batching four slots per trip. Power became the tightest lane, dropping under 25% at t=11776 and under 10% at t=14635, prompting agent 0 to keep cycling Z3/Z4 crystal runs through t=16388-18000 without ever letting power reach zero. Two node depletion events occurred, node 10 at t=5729 and node 7 at t=16150, both regenerating shortly after (t=7125, t=17821) and the controller reassigned agent 0 to node 11 at Z4 within one service loop (t=6470-7908). Stale dispatches were frequent, with 127/367 dispatch turns flagged stale (t=0, E.2) and several failed deposits from slot misreads occurred at t=1011, t=10909, and t=11677. The episode ended cleanly with integrity at 100 throughout (t=33 to t=18000) and a terminal segment of pure observes from t=17821 to t=17991 while buffers coasted to the horizon.

Notable failure (t=[1011, 11677]): Repeated failed_precondition deposits targeting slots that had already been emptied by processing output relocation, e.g. at t=1011, t=10909, and t=11677. Why: The controller's basis for the dispatch was stale (process had already completed and output moved to a different slot), causing it to target the wrong slot for deposit as flagged by the STALE basis annotations.

