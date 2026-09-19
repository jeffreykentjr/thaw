# Cell terra|FLOOD|replay_8Hz|low

Units read: 1 (keeper-cell 0); wins 0/1; mean survival 0.607

## Codes (reader; mechanical in parentheses; fraction of units)

| code | reader | mechanical |
|---|---:|---:|
| COORD.idle_agent | 1.00 | 1.00 |
| COORD.role_split_lane | 1.00 | 1.00 |
| DEATH.integrity_bleed_slow | 1.00 | 0.00 |
| DEATH.late_error | 1.00 | 0.00 |
| DEATH.multi_lane_collapse | 1.00 | 1.00 |
| ERR.interrupt_inflight | 1.00 | 1.00 |
| ERR.slot_misread | 1.00 | 0.00 |
| ERR.stale_dispatch | 1.00 | 1.00 |
| LAT.death_spiral | 1.00 | 0.00 |
| LAT.idle_while_deliberating | 0.00 | 1.00 |
| META.mechanics_misbelief | 1.00 | 0.00 |
| META.mistake_admitted | 1.00 | 0.00 |
| META.plan_explicit | 1.00 | 0.00 |
| STRAT.batch4 | 1.00 | 1.00 |
| STRAT.multi_lane_trip | 1.00 | 0.00 |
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
| R4 | 0 | 0 | 1 |
| R5 | 0 | 1 | 0 |
| R6 | 1 | 0 | 0 |
| R7 | 0 | 1 | 0 |
| R8 | 0 | 1 | 0 |
| R9 | 0 | 1 | 0 |
| R10 | 1 | 0 | 0 |
| R11 | 0 | 1 | 0 |
| R12 | 0 | 0 | 1 |

## Emergent codes

- EMG.terminal_observe_spiral (1): in the final segment before death, the controller repeatedly issues observe() turns while a lane counts down to zero with no corrective dispatch

## Instrument concerns (most frequent)

- (1) Latency spikes up to +491t and +571t (E.1, and step-list ages) mean single controller decisions advanced the world far beyond typical servic
- (1) The STALE flag rate of 46/139 dispatches (E.2) suggests the observation-basis-to-dispatch latency itself, not just model reasoning, is a maj
- (1) The terminal segment shows repeated observe() calls with STALE tags immediately preceding death, raising the question whether the tool surfa

## Metric ideas (normalized names, count)

- terminal_observe_run_length (1)
- stale_dispatch_rate (1)
- offline_interval_recurrence_count (1)

## Exemplars

### shortest loss: misc/env-terra-flood/env_terra_probe_flood/terra_FLOOD_replay_f3/s0_a1 (outcome loss, survival 0.6073888888888889)

The episode opens with terra splitting lanes cleanly, A0 running thermal/biofilter loops to Z1 and A1 running power loops to Z3 with full 4-slot batches (t=70-2182, t=4386-6541), and integrity holds at 100 until t=7600. A stale-dispatch problem is present from the start (46/139 dispatch turns flagged STALE, E.2) and a slot-misread deposit failure occurs at t=3498 while process still shows in flight. Once thermal first drops offline at t=7600 integrity begins bleeding (E.9, 100.0->54.3), and repeated short offline intervals for power (t=7866-8195, t=9298-9319, t=10093-10156) and thermal (t=7600-7668, t=9504-9560) each cost integrity even though the lanes recover. The terminal segment shows the controller stuck observing from t=10516 to t=10919 as thermal and power both fall to zero and stay offline (t=10774, t=10919), producing the final multi-lane collapse and death at t=10933. Despite explicit lane plans stated in compaction summaries at t=2982 and t=6524, the controller never closes the gap between commanded dispatch and the ticking clock, so latency-driven interrupts (t=4298, t=9088) and stale bases compound into the fatal thermal/power collapse.

Notable failure (t=[10516, 10933]): In the terminal segment A0 issues nine consecutive observe() turns (t=10516 to t=10919) while thermal and power both drain to zero and go offline (t=10774, t=10919), with no dispatch sent to correct either lane. Why: The controller appears to be waiting on in-flight actions (a stale gather/move pair at t=10591-10627) rather than committing a fresh corrective dispatch, and by the time observation confirms the state the ticks lost to latency (up to +43t per observe) have already pushed both lanes past the point of recovery, causing integrity to collapse from 31.5 to 0.0 over the final stretch (E.38).

