# Cell luna|E133B50|replay_4Hz|low

Units read: 3 (keeper-cell 0); wins 3/3; mean survival 1.000

## Codes (reader; mechanical in parentheses; fraction of units)

| code | reader | mechanical |
|---|---:|---:|
| ADAPT.node_reassign_prompt | 1.00 | 0.00 |
| ADAPT.unlock_used | 0.33 | 0.00 |
| COORD.idle_agent | 0.33 | 0.33 |
| COORD.role_split_lane | 1.00 | 0.67 |
| ERR.failed_precondition_any3 | 0.00 | 1.00 |
| ERR.interrupt_inflight | 1.00 | 1.00 |
| ERR.slot_misread | 0.33 | 0.00 |
| ERR.stale_dispatch | 1.00 | 0.67 |
| META.mechanics_misbelief | 0.67 | 0.00 |
| META.mistake_admitted | 1.00 | 0.00 |
| META.plan_explicit | 1.00 | 0.00 |
| STRAT.batch1 | 0.33 | 0.00 |
| STRAT.batch4 | 1.00 | 1.00 |
| STRAT.lane_neglect | 0.33 | 0.00 |
| STRAT.reactive_refill | 0.67 | 0.00 |
| STRAT.stationary_coast | 0.67 | 0.00 |
| TURN.observe_heavy | 1.00 | 1.00 |
| TURN.observe_loop | 1.00 | 1.00 |
| WIN.clean | 0.67 | 1.00 |

## Rubric verdicts (met / not_met / not_applicable)

| dimension | met | not_met | n/a |
|---|---:|---:|---:|
| R1 | 3 | 0 | 0 |
| R2 | 1 | 2 | 0 |
| R3 | 2 | 1 | 0 |
| R4 | 0 | 1 | 2 |
| R5 | 0 | 3 | 0 |
| R6 | 2 | 1 | 0 |
| R7 | 0 | 3 | 0 |
| R8 | 0 | 1 | 2 |
| R9 | 0 | 3 | 0 |
| R10 | 3 | 0 | 0 |
| R11 | 3 | 0 | 0 |
| R12 | 0 | 0 | 3 |

## Emergent codes

- EMG.terminal_idle_coast (1): Controller deliberately switches to observe-only mode near the horizon once all buffers are judged safe for the remaining ticks.
- EMG.node_depletion_cycling (1): the agent repeatedly cycles between depleted and low-yield nodes for the same lane rather than switching lanes, resulting in shrinking gather batch sizes over time.
- EMG.survival_margin_reasoning (1): the model explicitly reasons that a single subsystem going offline near the end of the horizon would be survivable given high integrity, and chooses not to act.
- EMG.time_burning_dispatch (1): controller deliberately issues wasteful move_to trips near the horizon end to consume remaining simulated time when no lane needs service.

## Instrument concerns (most frequent)

- (1) Long idle spans (443t at t=12349-12792, 927t at t=14562-16266) appear tied to inference latency rather than model choice, per S.29's note th
- (1) compaction summaries occur every ~500 ticks (33 total) consuming significant narrative bandwidth; token budget effects on decision quality i
- (1) The T table shows an anomalously long idle span (t=7970-8672, 877t) and (t=7719-8706, 1136t) that the E log does not directly explain, sugge
- (1) 30 compactions over 18000 ticks at roughly 500-600 tick intervals produced consistent 'summary=ok' outputs but consumed significant turn bud
- (1) The final terminal segment (t=17934-18000) shows 9 of 10 last decisions as A0 observes with no dispatch, suggesting possible under-utilizati
- (1) The cycle table shows several trips with '?t' duration (A0.C18, A1.C19) for ABORTED cycles, meaning trip duration is not fully recoverable f
- (1) 27 compactions occurred but none are flagged as summary_unavailable or capped, so continuity looks clean, but the digest does not show raw s
- (1) STALE dispatch flags are only itemized for a subset of E lines (some failed_precondition lines lack the STALE annotation even though basis s

## Metric ideas (normalized names, count)

- stale_dispatch_rate (2)
- lane_reassignment_lag (1)
- terminal_coast_share (1)
- batch_size_decay_rate (1)
- terminal_coast_margin (1)
- terminal_idle_coast_ticks (1)

## Exemplars

### win: misc/econ-probe-lrate-luna/econ_probe_lrate-luna/luna_E133B50_replay_f2/s0_a1 (outcome win, survival 1.0)

The controller established a clean lane split early, with Agent 0 assigned thermal and Agent 1 assigned power at t=539, and this plan persisted with adjustments across all 33 compactions through t=17921. Power was the persistently critical lane, dropping below 25% by t=3354 and below 10% by t=4273, prompting the controller to repeatedly reroute Agent 1 between Z3 and Z4 crystal nodes as node 10 depleted (e.g. switch to Z4 documented at t=8762). Node depletion events at t=9200, t=10741, t=12025, and t=16580 forced reactive node reassignments, most visibly Agent 0 switching from Z1 to Z2 ore at t=9817. Several interruption and stale-dispatch errors occurred (t=46, t=3003, t=1641) but none proved fatal, and by t=17392 the controller judged all buffers safe and coasted to the horizon at t=18000 with integrity still at 100.

Notable failure (t=[11208, 11477]): A move command was issued to Agent 1 while it was still gathering, interrupting the in-flight gather at t=11208 (move_to interrupted at Z4), forcing a re-issue and leaving three completed crystal stacks instead of four. Why: The controller replaced an in-flight action rather than waiting, consistent with STALE-basis dispatch issues noted across the episode (46/429 dispatch turns flagged) and its own admitted mechanics confusion about non-blocking actions.

### median survival: misc/econ-probe-lrate-luna/econ_probe_lrate-luna/luna_E133B50_replay_f2/s201_a1 (outcome win, survival 1.0)

The controller established a stable role split early, with Agent 0 as thermal/biofilter supplier and Agent 1 as power supplier by t=569, and this division persisted through t=17485. Batching was strong through the mid-episode (t=2427 to t=12372 shows repeated gather x4 trips), but as home nodes depleted (t=13221 node 7 depleted, t=12581 node 9 depleted) batch sizes collapsed to single-slot trips by t=13611-18000. The episode carried a persistent STALE-dispatch problem, with 44 of 439 dispatches flagged stale at t=0 and repeated interrupt events at t=686, t=954-1730, and t=10297, though these caused only minor failed_precondition errors (t=983, t=1882, t=3317) with no lasting damage. In the terminal stretch the controller deliberately coasted, observing repeatedly (t=16562-17075, a 69-turn observe run) while power buffer sat near its floor (t=17485 Power ~15.78/50), reasoning at t=16865 that a late single-lane outage would be survivable given integrity 100. The episode ended in a clean win at t=18000 with all three lanes still online (T=25.0 P=13.4 B=24.6) and integrity never below 100.

Notable failure (t=[15512, 15512]): A1 process(input_slot=0,station=0) -> failed_precondition [out of range: 38.9 > 10.0] valid=false at R3>Z0@0.54 Why: The controller attempted to process while the agent was still 38.9 distance units from the station (outside the 10-unit range), reflecting a repeated misjudgment of when processing is permitted mid-route, consistent with the model's own admitted confusion documented at t=13964 and t=15693 about processing near versus far from the outpost while still on route.

