# Cell luna|E160S130B50|replay_8Hz|low

Units read: 3 (keeper-cell 2); wins 0/3; mean survival 0.872

## Codes (reader; mechanical in parentheses; fraction of units)

| code | reader | mechanical |
|---|---:|---:|
| ADAPT.no_reassign | 0.67 | 0.00 |
| ADAPT.node_reassign_late | 0.33 | 0.00 |
| COORD.idle_agent | 0.00 | 0.67 |
| COORD.role_split_lane | 0.33 | 0.00 |
| COORD.symmetric | 0.67 | 0.00 |
| DEATH.integrity_bleed_slow | 0.33 | 0.00 |
| DEATH.late_error | 1.00 | 0.00 |
| DEATH.single_lane_starvation | 1.00 | 1.00 |
| ERR.failed_precondition_any3 | 0.00 | 1.00 |
| ERR.interrupt_inflight | 1.00 | 1.00 |
| ERR.route_commit_mistake | 0.33 | 0.00 |
| ERR.slot_misread | 0.67 | 0.00 |
| ERR.stale_dispatch | 1.00 | 1.00 |
| LAT.death_spiral | 0.67 | 0.00 |
| LAT.idle_while_deliberating | 0.33 | 0.00 |
| LAT.thrash | 0.67 | 0.00 |
| META.mechanics_misbelief | 0.67 | 0.00 |
| META.mistake_admitted | 1.00 | 0.00 |
| META.plan_explicit | 1.00 | 0.00 |
| STRAT.batch1 | 0.33 | 0.33 |
| STRAT.batch4 | 1.00 | 0.67 |
| STRAT.lane_neglect | 0.33 | 0.00 |
| STRAT.multi_lane_trip | 0.33 | 0.00 |
| STRAT.reactive_refill | 1.00 | 0.00 |
| TURN.observe_heavy | 1.00 | 1.00 |
| TURN.observe_loop | 1.00 | 1.00 |
| TURN.polling_inflight | 0.67 | 0.00 |
| WIN.recovered_then_lost | 0.00 | 0.67 |

## Rubric verdicts (met / not_met / not_applicable)

| dimension | met | not_met | n/a |
|---|---:|---:|---:|
| R1 | 0 | 3 | 0 |
| R2 | 3 | 0 | 0 |
| R3 | 0 | 3 | 0 |
| R4 | 1 | 1 | 1 |
| R5 | 0 | 3 | 0 |
| R6 | 3 | 0 | 0 |
| R7 | 0 | 3 | 0 |
| R8 | 0 | 0 | 3 |
| R9 | 1 | 2 | 0 |
| R10 | 2 | 1 | 0 |
| R11 | 0 | 3 | 0 |
| R12 | 0 | 0 | 3 |

## Emergent codes

- EMG.long_haul_overreach (1): Controller commits both agents to a distant plentiful node (Z4) for a critical lane when the round-trip time exceeds the lane's remaining runway, causing the exact outage it was trying to prevent.
- EMG.parallel_same_lane_convergence_leaves_lane_short (1): Both agents dispatched to the same zone for non-critical lanes while the critical lane's buffer is near zero, so the critical lane receives no service for a full round trip.
- EMG.terminal_observe_coast (1): In the final integrity-drain window the controller spends nearly all turns on observe rather than any recovery dispatch, watching the buffer read zero.
- EMG.long_haul_lane_penalty (1): The controller migrates the binding lane's sourcing to a much longer node (Z4, ~370t each way) for supply reasons, halving that lane's deposit cadence just as it becomes critical.
- EMG.role_reassignment_churn (1): The stated lane ownership of each agent is swapped repeatedly across compaction summaries, so no stable per-agent lane specialization persists.
- EMG.long_route_gamble_under_low_power (1): Dispatching an agent on the long Z4 chain for cryo while the power buffer is already near or below one round of runway, after the model itself named this as the prior cause of failure.
- EMG.terminal_observe_paralysis (1): In the final offline interval the controller spends nearly all decision turns observing a zero-power buffer instead of dispatching recovery work.

## Instrument concerns (most frequent)

- (1) Header WARNING notes a mismatch: summary survival_ticks=13500 vs trace last tick=13536, so terminal tick reporting is slightly ambiguous.
- (1) The digest step list was moved to a sidecar (compressed=X step list moved to sidecar), limiting direct verification of individual dispatch-l
- (1) realized_gap=41.99 with cv=1.29 on the replay arm exceeds the certified holdable dispatch gap for this config (~29), so part of the power sh
- (1) E.2 reports 42/390 stale-basis dispatches with basis age p50=33 and 6 failures among them; the failed_precondition events at t=5803, t=5829,
- (1) Each observe advances 8-15 ticks (E.1 p50=11), so 1009 observes consumed a large share of simulated time; the observe-heavy pattern is partl
- (1) A1.C17 (t=16121-16448) shows '>Z0 ?t', so the final cycle is truncated by the terminal tick and its return leg cannot be judged.
- (1) A0.C7 records 'gather x5' against slots=4, so slot accounting on that line is ambiguous (likely a re-issued or interrupted gather rather tha
- (1) Replay arm at realized_gap=43.85 with cv=1.29 means every observe cost ~10-14 ticks (E.1 p50=10 p90=14 max=209); a large share of the 28.9%/

## Metric ideas (normalized names, count)

- runway_vs_roundtrip_ratio (1)
- stale_dispatch_rate (1)
- critical_lane_dispatch_share (1)
- lane_deposit_interarrival_vs_runway (1)
- node_distance_weighted_lane_yield (1)
- stale_dispatch_failure_rate (1)
- trip_runway_violation_count (1)
- admitted_lesson_recurrence_rate (1)
- offline_interval_observe_share (1)
- stale_dispatch_failure_yield (1)

## Exemplars

### shortest loss: misc/econ-probe-luna-rate-hard/econ_probe_luna-rate-hard/luna_E160S130B50_replay_f3/s0_a1 (outcome loss, survival 0.75)

The controller maintained a mostly lane-split arrangement (A0 leaning thermal, A1 leaning power/biofilter) through t=1259-11159 while running four- and five-slot gather trips such as at t=1302-2381 and t=2412-3515, but power's runway steadily eroded, first dipping below 10% at t=10778. Repeated interruption and stale-dispatch errors appear early, e.g. the t=2643-3732 double gather interrupt on A1 and the t=3486 stale process failure, symptomatic of heavy observe-driven latency (704 observes over 990 decisions per t=0-13500) including a 337-tick, 29-turn observe run at t=9116-9453. Power first went offline at t=11286-11881 for 595 ticks, integrity fell from 100 to 40 during that span (t=11286-11881), and the summary at t=12347 explicitly flagged power as still critical after recovery. The controller then committed both agents to a long Z4 haul (t=12347-13536) that could not beat the drain, and power went offline again at t=13104 and stayed offline until death at t=13500, with integrity declining from 40 to 0 over t=13104-13536. The terminal segment (t=13251-13500) shows the agents still returning and processing while power sat at 0.00 and integrity bled out, ending in DEATH by power at t=13500.

Notable failure (t=[12347, 13500]): Both agents were sent on a long Z4 CryoCrystal haul while power was already critical (~1.87/50) and recovering slowly; the round trip (t=12347-13536) was too slow to prevent a second power outage that began at t=13104 and never recovered before horizon/death at t=13500. Why: The controller's own compaction summary at t=13536 states 'Z4 hauling was too slow to prevent a power outage, but generated useful fuel', showing the model recognized the mismatch between travel time and lane runway only after the fact.

### median survival: misc/seed-t1_luna_econ/seed_t1_luna_econ/luna_E160S130B50_replay_f3/s201_a1 (outcome loss, survival 0.9137777777777778)

The controller settled quickly into a competent four-slot loop: after a tiny opening trip (t=29-1040 A0.C1 gathers x1) both agents ran full hauls, and by t=1041-1925 A0.C2 was depositing 20 units of cryo into power. The structural problem is that power's drain was never matched: power fell below 25 percent at t=1587, below 10 percent at t=11290, and after sourcing shifted to the distant Z4 node (A0.C9 at t=7811-8993, 369t each way) each power delivery arrived roughly every 1300 ticks, so the milestone at t=14391 reads P=2.4/50 while biofilter sat at 28.3. The immediate cause of death is a coordination error the model itself names at t=15422 ("this was efficient but left Power very low"): both agents were sent to Z1 for ore and xenoflora (A0.C14 from t=14672 and A1.C15 from t=14684) while power had a few hundred ticks of runway, and power went offline at t=15452 with A0 mid-process and A1 mid-move. The recovery attempt was botched by mechanics: after the retarget at t=15693 the gather at t=15749 failed with a full inventory, and cycle A1.C16 (t=15548-16120) returned with nothing for power. From t=16200 the controller effectively coasted with 16 observes and 2 dispatches while every terminal line reads P 0.00, and integrity hit 0.00 at t=16448 with 1552 ticks of horizon left.

Notable failure (t=[14672, 15452]): With power at 2.4/50 (t=14391) the controller dispatched both agents on ~570-tick Z1 round trips for thermal ore and xenoflora (A0.C14 at t=14672, A1.C15 at t=14684), leaving the binding lane unserved through its remaining runway; power went offline at t=15452. Why: Runway triage failed at the decision that mattered: the compaction summary at t=14391 correctly called Power critical, yet the next two dispatches served the two healthiest lanes, and the retarget plus inventory-full failure at t=15693-15749 consumed the only recovery window.

