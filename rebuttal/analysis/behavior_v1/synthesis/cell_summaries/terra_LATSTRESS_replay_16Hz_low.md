# Cell terra|LATSTRESS|replay_16Hz|low

Units read: 10 (keeper-cell 10); wins 0/10; mean survival 0.413

## Codes (reader; mechanical in parentheses; fraction of units)

| code | reader | mechanical |
|---|---:|---:|
| COORD.idle_agent | 0.80 | 1.00 |
| COORD.role_split_lane | 1.00 | 1.00 |
| COORD.symmetric | 0.20 | 0.00 |
| DEATH.integrity_bleed_slow | 1.00 | 0.00 |
| DEATH.late_error | 0.60 | 0.00 |
| DEATH.multi_lane_collapse | 0.90 | 0.60 |
| DEATH.single_lane_starvation | 0.20 | 0.40 |
| ERR.failed_precondition_any3 | 0.00 | 0.70 |
| ERR.route_commit_mistake | 0.20 | 0.00 |
| ERR.slot_misread | 1.00 | 0.00 |
| ERR.stale_dispatch | 1.00 | 1.00 |
| LAT.command_starvation | 1.00 | 0.00 |
| LAT.death_spiral | 1.00 | 0.00 |
| LAT.idle_while_deliberating | 1.00 | 1.00 |
| LAT.thrash | 0.20 | 0.00 |
| META.summary_unavailable | 0.10 | 0.00 |
| STRAT.batch1 | 0.90 | 0.80 |
| STRAT.batch4 | 0.80 | 0.20 |
| STRAT.lane_neglect | 0.20 | 0.00 |
| STRAT.multi_lane_trip | 0.10 | 0.00 |
| STRAT.reactive_refill | 1.00 | 0.00 |
| STRAT.single_lane_cycling | 1.00 | 0.00 |
| TURN.act_heavy | 1.00 | 0.70 |
| TURN.polling_inflight | 0.10 | 0.00 |
| WIN.recovered_then_lost | 0.00 | 1.00 |

## Rubric verdicts (met / not_met / not_applicable)

| dimension | met | not_met | n/a |
|---|---:|---:|---:|
| R1 | 0 | 10 | 0 |
| R2 | 2 | 8 | 0 |
| R3 | 0 | 10 | 0 |
| R4 | 10 | 0 | 0 |
| R5 | 0 | 10 | 0 |
| R6 | 10 | 0 | 0 |
| R7 | 0 | 10 | 0 |
| R8 | 0 | 0 | 10 |
| R9 | 4 | 6 | 0 |
| R10 | 0 | 0 | 10 |
| R11 | 0 | 10 | 0 |
| R12 | 0 | 10 | 0 |

## Emergent codes

- EMG.batch_shrink_under_pressure (2): Slots gathered per trip fall (4 -> 2 -> 1) as buffers deteriorate, reducing yield exactly when supply is most needed.
- EMG.arrival_bet_dispatch (2): Controller routinely issues the next action while its observation basis still shows the agent in transit, betting that arrival will have completed by execution time.
- EMG.deposit_below_drain_rate (2): Total lane deposits over the episode stay flat and far below the lanes' drain, so buffers monotonically fall from the start with no recovery of headroom.
- EMG.serial_single_slot_processing (2): After a full 4-slot gather the controller spends one decision turn per process and per deposit, so a single trip's payload takes hundreds of ticks to convert under latency.
- EMG.one_action_per_gap_serialization (1): Each gather slot is issued as a separate dispatch, so a 4-slot trip consumes ~14 dispatch turns and hundreds of ticks of realized latency.
- EMG.dispatch_per_action_step (1): Each unit of a multi-slot gather/process/deposit consumes its own dispatch turn, so one four-slot trip costs a dozen latency-advanced decisions and the trip stretches far beyond the nominal loop length.
- EMG.cycle_length_blowout (1): Mean cycle duration exceeds the certified loop length by an order of magnitude because latency is paid per sub-action rather than per trip.
- EMG.single_slot_pipeline_stall (1): Controller processes and deposits one slot at a time with a full dispatch round-trip per slot, so a 4-slot trip consumes many latency-priced turns and the return leg stretches over hundreds of ticks.
- EMG.per_slot_gather_redispatch (1): Each of the four gather slots is filled by a separate gather dispatch on the same node, multiplying latency cost per trip rather than one batched gather command.
- EMG.trip_yield_collapse_late (1): Batch size per trip shrinks monotonically over the episode (4 -> 2/3 -> 1) as the realized gap eats the loop, so throughput falls exactly when buffers are lowest.
- EMG.repeat_gather_polling (1): The controller re-issues gather on the same node on consecutive turns using a stale basis, spending latency instead of advancing the cycle.
- EMG.batch_size_decay_under_pressure (1): Batch size falls monotonically over the episode (4 -> 3/2 -> 1 -> 0) as buffers worsen, cutting per-trip yield exactly when more is needed.

## Instrument concerns (most frequent)

- (1) realized_gap=27.61 against loop~50t means the arm itself is near-lethal: E.1 'latency_advanced_ticks p50=23 p90=32 max=56 over 59 turns' imp
- (1) 31 of 52 dispatches were flagged STALE (E.2) with basis age p50=52; the observation the model reasons from is systematically older than the 
- (1) Per-slot dispatch granularity: each gather/process/deposit of a single slot consumes one latency gap (X list t=114 through t=270), so batch4
- (1) No compaction and no clock tools were available/used (t=0 'no compactions', clock=0), so R10 and the clock-use codes cannot be exercised in 
- (1) Realized gap 28.12 against a certified holdable gap of ~8.8 on LATSTRESS means the arm is well above the survivability threshold; the loss i
- (1) 33/50 dispatches carry STALE flags with basis age p50=48 ticks, i.e. the observation the model acted on was on average a full loop old; fail
- (1) Each slot of gather/process/deposit appears to consume a separate dispatch turn (13 dispatches for one four-slot cycle at t=54-712), so the 
- (1) Idle spans in the T table are measured against a 3t threshold on a 50t loop, so much of the reported 66-83 percent idle is exactly the contr

## Metric ideas (normalized names, count)

- batch_size_trend_over_episode (2)
- stale_basis_age_at_failure (2)
- batch_size_trend_slope (2)
- dispatches_per_delivered_unit (2)
- slots_per_dispatch_turn (2)
- dispatches_per_completed_slot (1)
- offline_ticks_attributable_to_inflight_wait (1)
- dispatches_per_completed_trip (1)
- stale_dispatch_share_and_cost (1)
- critical_lane_trip_commit_ratio (1)
- dispatches_per_delivered_slot (1)
- lane_refill_period_vs_runway (1)
- stale_failure_cost_ticks (1)
- slots_per_dispatch_yield (1)
- stale_failure_gap_cost (1)

## Exemplars

### shortest loss: misc/seed-tl_terra_16/seed_tl_terra_16/terra_LATSTRESS_replay_f4/s204_a1 (outcome loss, survival 0.37142857142857144)

The controller opened with a clean lane split - A0 to zone 1 for thermal ore and A1 to zone 3 for cryo/power (t=70 A0 move_to(target_zone=1), t=90 A1 move_to(target_zone=3)) - and never observed again after t=49, running act-heavy with 39 dispatches and 2 observes. But the realized gap of 28.95 against a ~50t loop meant each agent got a command only every ~20-60 ticks, so both agents sat idle about 80 percent of survival (t=0-1300 A0 idle=1047t, A1 idle=1040t) and only 8 deposits landed in the whole episode. Batching collapsed after the first trips: A0.C1 and A1.C1 gathered x2 but every subsequent cycle gathered x1 (t=723, t=748, t=999, t=1021), halving already-scarce throughput on a config whose ideal is four slots per trip. Power crossed 10 percent at t=724, went offline at t=788, recovered at t=885, went offline again at t=978 and t=1258, and integrity bled from 99.85 at t=788 to 0.00 at t=1300 with power named as the killing lane. Twenty-nine of 43 dispatches were STALE-basis (basis age p50=51, max=129), producing four failed preconditions including slot misreads at t=384, t=567 and t=864 that each cost a whole gap window.

Notable failure (t=[684, 977]): After the first pair of two-slot trips, both agents reverted to single-slot trips (t=723 A0 gather XenofloraSample while thermal was 8.62 and power 2.50; t=748 A1 gather x1 CryoCrystal), so each ~300-tick round returned only ~3 units of buffer per lane against a 50-tick loop economy. Why: On LATSTRESS the per-dispatch yield rises with slots gathered, and the realized gap of 28.95 already limited the controller to a handful of dispatches per agent; spending a full round trip on one slot guaranteed the 8 total deposits could not keep pace with power's 0.03936 drain, and A0 also spent that round on biofilter (B 12.01, the healthiest lane) instead of the two lanes below 10 percent.

### median survival: misc/seed-tl_terra_16/seed_tl_terra_16/terra_LATSTRESS_replay_f4/s209_a1 (outcome loss, survival 0.418)

The controller opened with a clean lane split, sending A0 to zone 3 for cryo (power) and A1 to zone 1 for ore (thermal), each filling all four slots (t=74-753 A0.C1 gather x4, t=87-732 A1.C1 gather x4), which is the right batch size for LATSTRESS. But the loop was executed one micro-action per decision turn under a realized gap of 25.57 ticks (t=0 'latency_advanced_ticks p50=21 p90=36 max=51 over 59 turns'), so a single 4-slot cycle took ~680 ticks against a ~50t loop and both agents sat idle over 77 percent of the episode (t=0-1463 A0 idle=1197t, A1 idle=1132t). Two thirds of dispatches were issued on stale observations (t=0 'STALE-basis dispatches: 33/54 dispatch turns'), producing three failed preconditions early (t=319, t=400, t=495) and repeated command starvation, e.g. A1's return move at t=968 with basis age 113. Power drained to zero first and went offline twice (t=969-1038, t=1202-1266) before both thermal and power hit zero at t=1354, after which integrity bled from 74.0 to 0.0 (t=1354-1463 E.17). The terminal choices compounded this: at t=1329-1353 both agents were dispatched outward again, A1's zone-3 trip aborted with no gather (t=1354-1463 A1.C3) and A0 gathered a single ore slot at t=1401 while both killing lanes were already at 0.00.

Notable failure (t=[931, 1038]): Power was allowed to run to zero (t=969 power OFFLINE, buffer 0.00) while A0's cryo cargo sat undelivered: the return move was dispatched only at t=931 on a 51-tick-stale basis, and the first deposit of the trip did not land until t=1037, closing the offline interval 69 ticks late. Why: The controller's per-action serialization plus a ~26-tick realized gap made the pipeline latency (gather->move->process->deposit, ~15 turns) far longer than power's runway at 0.03936 drain, so each in-flight action ended long before the next command arrived and the buffer crossed zero while goods existed in inventory.

