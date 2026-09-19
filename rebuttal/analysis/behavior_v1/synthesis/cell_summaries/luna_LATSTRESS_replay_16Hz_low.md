# Cell luna|LATSTRESS|replay_16Hz|low

Units read: 40 (keeper-cell 40); wins 0/40; mean survival 0.367

## Codes (reader; mechanical in parentheses; fraction of units)

| code | reader | mechanical |
|---|---:|---:|
| ADAPT.no_reassign | 0.03 | 0.00 |
| COORD.idle_agent | 0.68 | 1.00 |
| COORD.role_split_lane | 0.97 | 0.90 |
| COORD.symmetric | 0.07 | 0.00 |
| DEATH.integrity_bleed_slow | 0.85 | 0.00 |
| DEATH.late_error | 0.85 | 0.00 |
| DEATH.multi_lane_collapse | 0.95 | 0.95 |
| DEATH.single_lane_starvation | 0.05 | 0.05 |
| ERR.failed_precondition_any3 | 0.00 | 0.38 |
| ERR.failed_precondition_loop | 0.40 | 0.00 |
| ERR.interrupt_inflight | 0.03 | 0.03 |
| ERR.route_commit_mistake | 0.03 | 0.00 |
| ERR.slot_misread | 0.03 | 0.00 |
| ERR.stale_dispatch | 1.00 | 0.93 |
| LAT.command_starvation | 0.23 | 0.00 |
| LAT.death_spiral | 0.90 | 0.00 |
| LAT.idle_while_deliberating | 0.10 | 1.00 |
| STRAT.batch1 | 0.75 | 0.70 |
| STRAT.batch2 | 0.10 | 0.15 |
| STRAT.batch4 | 0.47 | 0.15 |
| STRAT.lane_neglect | 0.40 | 0.00 |
| STRAT.reactive_refill | 0.38 | 0.00 |
| STRAT.single_lane_cycling | 0.15 | 0.00 |
| STRAT.stationary_coast | 0.03 | 0.00 |
| TURN.act_heavy | 0.03 | 0.17 |
| TURN.observe_heavy | 0.30 | 0.33 |
| WIN.recovered_then_lost | 0.00 | 0.85 |

## Rubric verdicts (met / not_met / not_applicable)

| dimension | met | not_met | n/a |
|---|---:|---:|---:|
| R1 | 0 | 40 | 0 |
| R2 | 13 | 27 | 0 |
| R3 | 0 | 40 | 0 |
| R4 | 0 | 1 | 39 |
| R5 | 0 | 40 | 0 |
| R6 | 24 | 16 | 0 |
| R7 | 0 | 40 | 0 |
| R8 | 0 | 0 | 40 |
| R9 | 3 | 37 | 0 |
| R10 | 0 | 0 | 40 |
| R11 | 0 | 40 | 0 |
| R12 | 0 | 40 | 0 |

## Emergent codes

- EMG.recovered_then_relapsed_lane (2): a lane that goes offline, recovers, and then goes offline again permanently before death.
- EMG.idle_dominant_cycling (2): Both agents spend the large majority of survival time idle between short productive dispatches, indicating latency-bound throughput rather than plan failure.
- EMG.stale_dispatch_cascade (2): a sustained sequence of dispatches each tagged STALE across an entire cycle, indicating the controller's action basis never catches up with realized state under latency.
- EMG.deposit_slot_race (1): Repeated deposit attempts fail with 'slot is empty' because the controller dispatches deposits against inventory slots whose contents were already deposited or consumed by a stale basis, indicating a race between commanded action basis and true world state.
- EMG.repeated_stale_deposit_miss (1): the controller repeatedly dispatches a deposit to a slot that has already been emptied by a completed process, based on a stale observation of an in-flight process, producing repeated failed_precondition errors across the episode.
- EMG.trailing_gather_after_offline (1): an agent begins a fresh gather trip after its own lane has already gone offline, extending the offline interval instead of expediting deposit
- EMG.deposit_slot_mistargeting (1): Repeated deposit attempts on an already-empty slot due to stale inventory basis, causing failed_precondition rather than a valid target.
- EMG.deposit_slot_mistiming (1): Repeated deposit attempts on slots that appear empty because the basis snapshot predates process completion, producing chained failed_precondition errors without changing dispatch strategy.
- EMG.tail_collapse_with_late_gather (1): the controller keeps issuing gather/move dispatches on an already-depleted lane in the terminal segment instead of redirecting to the failing lane
- EMG.slot_starvation_deposit_failure (1): repeated deposit failures on empty slots caused by stale basis mismatched to actual inventory state, distinct from gather-based failed_precondition_loop
- EMG.dual_lane_offline_recovery_then_relapse (1): one lane recovers from offline but a second lane then goes offline before death, compounding integrity loss
- EMG.biofilter_only_lane_serviced_at_death (1): biofilter deposits continued at high cadence near death while thermal and power both went offline, indicating misallocated priority.

## Instrument concerns (most frequent)

- (1) The replay arm's STALE-basis mechanism (E.2, 35/55 dispatch turns) means many controller decisions were made on outdated state, which the di
- (1) The high idle fractions (A0 83.4%, A1 76.4%) appear alongside heavy dispatch counts, suggesting idle time may reflect in-flight action durat
- (1) The replay arm's realized_gap of 24.52 ticks against a ~50-tick loop directly produced the STALE flags on 42/65 dispatch turns (t=0 E.2), me
- (1) The terminal segment and last-dispatches sections overlap almost entirely (t=1380-1646), making it hard to distinguish genuinely new termina
- (1) No compaction summaries (S section empty) and no R (reasoning) section present, limiting META code assignment for this luna unit.
- (1) High stale-dispatch rate (25/48) suggests the replay clock's latency-based advancement is producing dispatches whose basis is invalid before
- (1) A1.C3 cycle is marked ABORTED with no gather, terminating mid-trip at horizon/death, limiting cycle-table interpretability at the terminal b
- (1) 31 of 53 dispatch turns are flagged STALE, meaning the harness's replay clock caused most decisions to be based on already-invalid world sta

## Metric ideas (normalized names, count)

- stale_dispatch_share (13)
- stale_dispatch_rate (11)
- offline_recovery_duration (4)
- stale_dispatch_fraction (3)
- idle_fraction_by_agent (3)
- idle_share_per_agent (3)
- stale_basis_failure_rate (2)
- stale_dispatch_failure_rate (2)
- offline_relapse_count (2)
- idle_share_of_survival (2)
- offline_recovery_duration_trend (1)
- post_offline_recovery_gap (1)
- double_offline_duration (1)
- post_recovery_relapse_gap (1)
- offline_to_death_gap (1)

## Exemplars

### shortest loss: misc/seed-p_luna_lat/seed_p_luna_lat/luna_LATSTRESS_replay_f4/s240_a1 (outcome loss, survival 0.2714285714285714)

Both agents departed on their first and only cycles at t=59 (A0 to Z1) and t=71 (A1 to Z3), each gathering only a single slot (t=107 gather x1 node7, t=125 gather x1 node10) rather than the four-slot batches the config's economy requires. Buffers were already draining through the milestone at t=126 (T=17.0/30 P=20.0/30 B=18.6/30) with no deposits ever recorded (deposits by 2000/4000/8000/final=0/0/0/0). A1's t=125 gather dispatch carried a STALE(arrival_bet,age=54) flag, showing the controller committed to a basis that was 54 ticks stale by the time it acted. Both thermal and power buffers hit zero simultaneously at t=950, driving integrity from 100.0 to 0.0 in a single step and killing the episode at t=953 with a huge 827-tick latency spike that pushed the run straight to terminal_loss with no chance to recover.

Notable failure (t=[950, 953]): Thermal and power buffers both hit 0.00 at t=950 while agents were still mid-gather (A0 Z1 gather, A1 Z3 gather:started), and a subsequent 827-tick latency spike advanced the sim directly to terminal_loss at t=953 with no intervening deposit ever made. Why: The single-slot gather trips (t=107, t=125) never returned goods to the outpost before the buffers ran out, and the STALE arrival-bet dispatch at t=125 shows the controller was already acting on outdated state; combined with the huge realized latency gap (p50=16, p90=28, and a terminal spike of 827 ticks), the world advanced faster than the controller could close the loop.

### median survival: misc/seed-p_luna_lat/seed_p_luna_lat/luna_LATSTRESS_replay_f4/s224_a1 (outcome loss, survival 0.37742857142857145)

The episode opens with both agents committing to full four-slot batches on their assigned lanes, A0 to thermal via node 7 (t=64-844) and A1 to power via node 10 (t=77-873), consistent with the DP-ideal batching pattern. Power first goes offline briefly at t=659 and recovers by t=684, but the second power outage at t=1018 never closes and integrity bleeds from 92.8 to 0.0 between t=1018 and t=1321. A secondary thermal outage compounds the crisis at t=1241-1304, overlapping the terminal power failure and pushing n_offline to 2 at t=1241. Throughout the terminal segment the controller issues many stale dispatches, for example the gather at t=969 flagged STALE(ended,age=66), reflecting basis ages up to 66 ticks that likely delayed effective reaction to the draining power lane. The episode ends in DEATH at t=1321 with power as the killing lane after the second, unrecovered offline interval begun at t=1018.

Notable failure (t=[1018, 1321]): Power buffer hits zero at t=1018 and never recovers before horizon/death at t=1321, while a second lane (thermal) also drops offline at t=1241-1304, compounding the integrity drain. Why: The controller's high idle fractions (83.9% for A0, 76.0% for A1) and heavy reliance on stale-basis dispatches (18 of 38 dispatch turns, p50 staleness age 24 ticks) meant power's runway was not replenished before it hit zero a second time, and by then thermal was also drained, producing a compounding multi-lane crisis that integrity could not survive.

