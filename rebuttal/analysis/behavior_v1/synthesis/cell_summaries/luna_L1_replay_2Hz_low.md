# Cell luna|L1|replay_2Hz|low

Units read: 1 (keeper-cell 0); wins 1/1; mean survival 1.000

## Codes (reader; mechanical in parentheses; fraction of units)

| code | reader | mechanical |
|---|---:|---:|
| COORD.role_split_lane | 1.00 | 1.00 |
| ERR.interrupt_inflight | 1.00 | 1.00 |
| ERR.stale_dispatch | 1.00 | 0.00 |
| META.mistake_admitted | 1.00 | 0.00 |
| META.plan_explicit | 1.00 | 0.00 |
| STRAT.batch4 | 1.00 | 1.00 |
| STRAT.reactive_refill | 1.00 | 0.00 |
| STRAT.stationary_coast | 1.00 | 0.00 |
| TURN.observe_heavy | 1.00 | 1.00 |
| TURN.observe_loop | 1.00 | 1.00 |
| WIN.clean | 1.00 | 1.00 |

## Rubric verdicts (met / not_met / not_applicable)

| dimension | met | not_met | n/a |
|---|---:|---:|---:|
| R1 | 1 | 0 | 0 |
| R2 | 1 | 0 | 0 |
| R3 | 1 | 0 | 0 |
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

- EMG.retarget_spam (1): controller repeatedly reissues the same move_to command to an in-flight agent, generating dozens of INTERRUPT lines without changing behavior
- EMG.end_of_horizon_parking (1): in the final segment the controller sends both agents on movement loops purely to burn clock ticks rather than for gathering

## Instrument concerns (most frequent)

- (1) The digest's TERMINAL SEGMENT and LAST DISPATCHES sections show the controller issuing move_to(target_zone=1) at t=17646 and t=17680 purely 
- (1) The extremely dense INTERRUPT event runs (dozens of consecutive move_to retargets, e.g. E.57-E.104) may reflect a harness quirk where every 

## Metric ideas (normalized names, count)

- redundant_retarget_rate (1)
- end_of_horizon_coast_fraction (1)

## Exemplars

### win: misc/compaction-probe-120k-v1/compaction_probe_120k_v1/luna_L1_replay_f1/s0_a1 (outcome win, survival 1.0)

The episode wins cleanly at t=18000 with integrity holding at 100.0 throughout, never dropping below the initial floor set at t=3. Both agents ran role-split lane assignments from the start (A0 thermal/biofilter via Z1, A1 power via Z3/Z4), sustaining full four-slot batches at t=791-4982 before node depletion around t=8502-17205 forced smaller, reactive loads. A large fraction of decision turns were pure observes (observe=5089 of 5880 decision turns), including a 122-turn consecutive observe run at t=17683-17998 as buffers were judged safe for the remaining horizon. The controller repeatedly issued redundant move_to retargets while agents were already in flight, producing dense INTERRUPT clusters (e.g. t=7506-7688, t=13846-13949, t=16057-16862) that consumed dispatch turns without changing outcomes. In the final ~1000 ticks (t=16665-18000) the model explicitly shifted to a coast strategy, parking both agents and using observe/movement solely to advance the clock toward the horizon.

Notable failure (t=[7506, 7688]): Controller issued dozens of consecutive move_to retargets to the same in-flight agent, generating repeated INTERRUPT events without altering the actual route (e.g. E.57 through E.104) Why: The model appears to misjudge move_to as a safe no-op re-issue for advancing time, burning many dispatch turns on redundant commands instead of waiting via observe, consistent with S.29's stated belief that reissuing move_to is 'safe but unnecessary'

