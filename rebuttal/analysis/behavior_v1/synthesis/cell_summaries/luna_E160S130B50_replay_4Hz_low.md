# Cell luna|E160S130B50|replay_4Hz|low

Units read: 1 (keeper-cell 0); wins 0/1; mean survival 0.919

## Codes (reader; mechanical in parentheses; fraction of units)

| code | reader | mechanical |
|---|---:|---:|
| COORD.role_split_lane | 1.00 | 0.00 |
| DEATH.integrity_bleed_slow | 1.00 | 0.00 |
| DEATH.late_error | 1.00 | 0.00 |
| DEATH.single_lane_starvation | 1.00 | 1.00 |
| ERR.failed_precondition_any3 | 0.00 | 1.00 |
| ERR.failed_precondition_loop | 1.00 | 0.00 |
| ERR.interrupt_inflight | 1.00 | 1.00 |
| ERR.slot_misread | 1.00 | 0.00 |
| ERR.stale_dispatch | 1.00 | 0.00 |
| LAT.death_spiral | 1.00 | 0.00 |
| META.mistake_admitted | 1.00 | 0.00 |
| META.plan_explicit | 1.00 | 0.00 |
| STRAT.bank_to_max | 1.00 | 0.00 |
| STRAT.batch4 | 1.00 | 1.00 |
| STRAT.reactive_refill | 1.00 | 0.00 |
| TURN.observe_heavy | 1.00 | 1.00 |
| TURN.observe_loop | 1.00 | 1.00 |
| WIN.recovered_then_lost | 0.00 | 1.00 |

## Rubric verdicts (met / not_met / not_applicable)

| dimension | met | not_met | n/a |
|---|---:|---:|---:|
| R1 | 0 | 1 | 0 |
| R2 | 1 | 0 | 0 |
| R3 | 0 | 1 | 0 |
| R4 | 0 | 1 | 0 |
| R5 | 0 | 1 | 0 |
| R6 | 1 | 0 | 0 |
| R7 | 0 | 1 | 0 |
| R8 | 0 | 0 | 1 |
| R9 | 0 | 1 | 0 |
| R10 | 1 | 0 | 0 |
| R11 | 0 | 1 | 0 |
| R12 | 0 | 0 | 1 |

## Emergent codes

- EMG.long_haul_zone_switch (1): controller relocates a lane's gather trips to a farther node (Z3->Z4) after the nearer node depletes, incurring longer round trips that worsen buffer timing.
- EMG.observe_polling_for_arrival (1): repeated observe calls used solely to detect an in-flight agent's arrival, each consuming ticks and inflating observe share without advancing dispatches.

## Instrument concerns (most frequent)

- (1) The E log shows dozens of near-duplicate INTERRUPT move_to retargeted lines in short succession (e.g. t=45-2977) that may reflect the harnes
- (1) The digest's X step list was moved to a sidecar (digest_version=1.1 est_tokens=25483 compressed=X step list moved to sidecar) so per-step gr
- (1) A1.C19's trip end time is marked '>Z0 ?t' (t=15963-16549), indicating an incomplete/truncated cycle record at the point of death.

## Metric ideas (normalized names, count)

- power_round_trip_vs_runway_ratio (1)
- interrupt_storm_density (1)
- observe_run_to_dispatch_ratio_in_terminal_window (1)

## Exemplars

### shortest loss: misc/econ-probe-luna-rate-hard/econ_probe_luna-rate-hard/luna_E160S130B50_replay_f2/s0_a1 (outcome loss, survival 0.9193888888888889)

The controller split lanes cleanly early on (t=649 plan assigns Agent 0 to thermal and Agent 1 to power/biofilter), but power drained faster than the long Z3/Z4 CryoCrystal round trips could resupply, dropping below 25% by t=1881 and below 10% by t=2646. Repeated interrupt storms plagued the opening 3000 ticks (e.g. t=45-2977 many INTERRUPT move_to retargeted lines) as the model re-issued move commands mid-transit, wasting no simulated time directly but reflecting poor turn discipline. Power first went fully offline at t=13520 for 282 ticks, recovered briefly at t=13802, went offline again at t=15640-15939, and finally collapsed for good at t=16145, draining integrity from 71.5 to 0 by t=16549. In the terminal segment the controller issued 15 straight observe calls (t=16431-16543) while power sat at 0.00 and integrity bled out, unable to close the gap before the horizon. The killing lane was power alone (t=16549 DEATH killing lane(s): power) while thermal and biofilter remained healthy, consistent with a single-lane starvation death driven by an over-long Power supply chain.

Notable failure (t=[16145, 16549]): Power went offline a third and final time at t=16145 while Agent 0 was mid-move to Z3 and Agent 1 mid-move to Z0, and never recovered before the horizon at t=16549 despite in-flight gather/process actions continuing. Why: The controller had committed both agents to long round trips (Z3/Z4 CryoCrystal) whose duration exceeded power's runway once the buffer was already critical (~0.5/50 at t=16108), so no delivery could arrive before the buffer hit zero and integrity finished draining to 0.

