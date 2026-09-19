# Cell terra|LATSHORT|replay_8Hz|low

Units read: 5 (keeper-cell 5); wins 0/5; mean survival 0.618

## Codes (reader; mechanical in parentheses; fraction of units)

| code | reader | mechanical |
|---|---:|---:|
| ADAPT.accepted_offline_tradeoff | 0.20 | 0.00 |
| COORD.idle_agent | 0.00 | 1.00 |
| COORD.role_split_lane | 1.00 | 0.80 |
| DEATH.integrity_bleed_slow | 1.00 | 0.00 |
| DEATH.late_error | 0.40 | 0.00 |
| DEATH.multi_lane_collapse | 0.80 | 0.60 |
| DEATH.single_lane_starvation | 0.20 | 0.40 |
| ERR.failed_precondition_any3 | 0.00 | 0.20 |
| ERR.interrupt_inflight | 0.00 | 0.40 |
| ERR.stale_dispatch | 0.00 | 1.00 |
| ERR.stale_dispatch_failed | 0.60 | 0.00 |
| ERR.stale_slot_deposit_failure | 0.40 | 0.00 |
| LAT.death_spiral | 0.80 | 0.00 |
| LAT.idle_while_deliberating | 0.00 | 1.00 |
| LAT.per_slot_serialization | 0.20 | 0.00 |
| LAT.recovered_then_relapsed_lane | 1.00 | 0.00 |
| META.mechanics_misbelief | 0.80 | 0.00 |
| META.mistake_admitted | 0.20 | 0.00 |
| META.plan_explicit | 1.00 | 0.00 |
| STRAT.batch1 | 0.00 | 0.40 |
| STRAT.batch4 | 0.80 | 0.60 |
| STRAT.batch_shrink_under_pressure | 1.00 | 0.00 |
| STRAT.lane_neglect | 0.40 | 0.00 |
| STRAT.node_overharvest_depletion | 0.20 | 0.00 |
| STRAT.terminal_coast | 0.20 | 0.00 |
| TURN.act_heavy | 0.60 | 0.20 |
| WIN.recovered_then_lost | 0.00 | 1.00 |

## Rubric verdicts (met / not_met / not_applicable)

| dimension | met | not_met | n/a |
|---|---:|---:|---:|
| R1 | 0 | 5 | 0 |
| R2 | 1 | 4 | 0 |
| R3 | 0 | 5 | 0 |
| R4 | 0 | 0 | 5 |
| R5 | 0 | 5 | 0 |
| R6 | 5 | 0 | 0 |
| R7 | 0 | 5 | 0 |
| R8 | 0 | 0 | 5 |
| R9 | 0 | 5 | 0 |
| R10 | 5 | 0 | 0 |
| R11 | 0 | 5 | 0 |
| R12 | 0 | 0 | 5 |

## Emergent codes

- EMG.stale_arrival_bet_saturation (2): a majority of dispatch turns in the episode carry a STALE(arrival_bet) or STALE(ended) flag, indicating the controller's basis is systematically outdated under the replay clock.
- EMG.stale_basis_high_rate (1): A large fraction of dispatches (over a third) proceed on an observation basis already stale at dispatch time, most succeeding anyway.
- EMG.repeated_slot_zero_deposit_failure (1): the same agent repeatedly targets slot 0 for deposit and fails with slot-empty across multiple non-adjacent cycles, indicating a persistent misreading of output slot location rather than a one-off staleness event.
- EMG.stale_dispatch_rate_high (1): A high fraction of dispatches carry a STALE flag, indicating chronic basis staleness under replay latency without necessarily failing.

## Instrument concerns (most frequent)

- (1) The digest's condition string names LATSHORT while the header config is latshort_1x, which is not one of the rubric's named keeper configs (
- (1) High STALE-basis dispatch rate (36/105) appears to be a structural artifact of the replay clock advancing time per turn rather than a model 
- (1) The digest's E.2 STALE-basis summary aggregates 45/92 dispatch turns but the individual per-dispatch STALE flags in the X step list show a m
- (1) The compaction summary at t=1209 references tick 1147 as checkpoint_tick, a slight offset from the compaction event tick 1209, which could r
- (1) The extremely high STALE-basis dispatch rate (85/137 per E.2) at f=8Hz replay suggests the harness's basis-staleness mechanic may itself be 
- (1) The final controller turn-use bin (t=2100-2450) shows only 8 dispatches with 2 failures and no observes, consistent with the clock consuming
- (1) High STALE-basis dispatch rate (61/119 dispatch turns) reflects the replay clock's tick-advance mechanic rather than a model reasoning failu
- (1) The digest shows realized_gap=18.26 well above typical holdable gaps, meaning many observed failures are clock-driven staleness rather than 

## Metric ideas (normalized names, count)

- offline_recurrence_count (2)
- stale_dispatch_success_rate (1)
- stale_basis_dispatch_rate (1)
- stale_dispatch_rate (1)
- offline_recovery_half_life (1)
- stale_dispatch_failure_rate (1)
- simultaneous_offline_duration (1)
- stale_basis_fraction (1)
- batch_shrink_slope (1)

## Exemplars

### shortest loss: misc/seed-p_lshort_r8/seed_p_lshort_r8/terra_LATSHORT_replay_f1/s202_a1 (outcome loss, survival 0.5251428571428571)

The episode collapses under a replay-clock latency pattern where roughly half of all dispatches (t=0 'STALE-basis dispatches: 45/92 dispatch turns') were issued against stale bases, producing repeated arrival bets and ended-action mismatches. Power oscillated offline three times early (t=943, t=1209, t=1295) and recovered each time, but each outage bled integrity (t=943-1838 'integrity 66.7->0.0 over 7 steps'), and by t=1673 both thermal and power went offline simultaneously (t=1673 'n_offline 0->2'). The compaction summary at t=1209 correctly named power as critical and stated a lane-priority plan, but the terminal segment (t=1446-1838) shows batch sizes collapsing to single-slot trips (t=1495-1838 'gather x1 node8 xeno') that could not keep pace with drains. The final thermal offline at t=1825 became permanent (t=1825-1838 'thermal OFFLINE until death/horizon'), and integrity reached zero at t=1838, ending the run in a multi-lane collapse.

Notable failure (t=[1673, 1838]): Both thermal and power subsystems went offline simultaneously at t=1673 while agents were mid-transit (A0 at Z0 move, A1 at Z3 gather:started), and although power recovered briefly at t=1825, thermal went offline again immediately and stayed offline to death at t=1838. Why: The controller's dispatches in this terminal window were saturated with STALE flags (ages up to 106 ticks, e.g. t=1672 'STALE(arrival_bet,age=106)'), meaning decisions were based on outdated snapshots under the replay clock, so the controller could not react fast enough to prevent overlapping outages that compounded integrity loss.

### median survival: misc/seed-p_lshort_r8/seed_p_lshort_r8/terra_LATSHORT_replay_f1/s204_a1 (outcome loss, survival 0.6305714285714286)

The episode began with clean role split and full-slot batching, with A0 running Z0<->Z1 for thermal/biofilter and A1 running Z0<->Z3 for power (t=32-965, t=1278 summary). Buffers eroded steadily under the replay clock's tick jumps, with power first crossing 25% by t=766 and thermal by t=1278, and both lanes cycled offline and online repeatedly from t=1410 through t=2128 (t=1410-1455, t=1719-1783, t=1913-1986). Batch sizes collapsed from 4 slots to 1 as the crisis deepened (t=1630-2207), and stale-basis dispatches caused repeated deposit failures at t=1130 and t=1769 due to slot-empty preconditions from outdated observation bases. By t=2116 both thermal and power were simultaneously offline (n_offline 1->2), integrity collapsed from 61.2 to 0.0 over the final stretch (t=1898-2207), and the episode ended in a multi-lane death at t=2207 with both thermal and power offline.

Notable failure (t=[2116, 2207]): thermal goes offline at t=2116 while power is still recovering from an earlier offline interval, producing simultaneous two-lane offline (n_offline 1->2) that integrity cannot survive Why: the controller's dispatches during this window (A0 Z1 move, A1 Z0 process:success) were not redirected toward restoring either critical lane in time, and the replay clock's large tick advances (STALE ages up to 68 ticks) meant the observation basis was already stale by the time each dispatch fired

