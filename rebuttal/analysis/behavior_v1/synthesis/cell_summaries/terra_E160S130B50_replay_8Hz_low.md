# Cell terra|E160S130B50|replay_8Hz|low

Units read: 1 (keeper-cell 0); wins 1/1; mean survival 1.000

## Codes (reader; mechanical in parentheses; fraction of units)

| code | reader | mechanical |
|---|---:|---:|
| COORD.role_split_lane | 1.00 | 0.00 |
| COORD.symmetric | 0.00 | 1.00 |
| DEATH.single_lane_starvation | 1.00 | 0.00 |
| ERR.failed_precondition_any3 | 0.00 | 1.00 |
| ERR.interrupt_inflight | 1.00 | 1.00 |
| ERR.stale_dispatch | 1.00 | 1.00 |
| META.mechanics_misbelief | 1.00 | 0.00 |
| META.mistake_admitted | 1.00 | 0.00 |
| META.plan_explicit | 1.00 | 0.00 |
| META.summary_capped | 0.00 | 1.00 |
| STRAT.batch4 | 1.00 | 1.00 |
| STRAT.reactive_refill | 1.00 | 0.00 |
| STRAT.stationary_coast | 1.00 | 0.00 |
| TURN.observe_heavy | 0.00 | 1.00 |
| TURN.observe_loop | 1.00 | 1.00 |
| WIN.recovered | 1.00 | 1.00 |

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

- EMG.route_length_lane_switch (1): controller switches the served node for a lane to a shorter round-trip route after recognizing timing risk (e.g., Z4 to Z3 for power).

## Instrument concerns (most frequent)

- (1) Compaction #14 at t=15625 was summary=CAPPED (3134 chars kept), potentially truncating map/resource state relevant to the power crisis recov
- (1) A1.C17's return leg duration is marked '>Z0 ?t' in the trip table, an incomplete/unavailable field at the terminal segment.

## Metric ideas (normalized names, count)

- route_choice_runway_ratio (1)
- post_outage_route_adjustment_lag (1)

## Exemplars

### win: misc/econ-probe-terra-rate-hard/econ_probe_terra-rate-hard/terra_E160S130B50_replay_f3/s0_a1 (outcome win, survival 1.0)

The episode ran a clean two-lane specialization with A0 covering thermal/power and A1 covering power/biofilter, batching four slots per trip through most of the run (t=43-1183 onward). Power buffer eroded steadily as the far Z4 crystal route lengthened round trips, culminating in a first brief power outage at t=13926-13943 and a second, longer 141-tick outage at t=14766-14907 that dropped integrity to 82.9 (t=14907). After the outage the controller explicitly switched A0 from the distant Z4 route to the shorter Z3 route to protect power (t=14380), and this adjustment held power online for the remainder of the run. The controller experienced sporadic mechanical errors, including a genuine in-flight interrupt on A1's process at t=10032 and multiple stale-basis deposit/gather failures (e.g., t=2381, t=14962). In the terminal segment the controller safely coasted, repeatedly observing at t=17843-17997 with both lanes stable, reaching the horizon at t=18000 for a win with a recovered offline interval.

Notable failure (t=[14766, 14907]): Power buffer hit zero and the subsystem went offline for 141 ticks, dragging integrity from 98.0 to 82.9. Why: A0's crystal run via the distant Z4 route (round trip ~370-400t) could not keep pace with power's drain rate while A1 was mid-transit, and dispatch latency further delayed the restorative deposit (a stale-basis failed deposit occurred at t=14893 and t=14962 during the outage window).

