# Cell luna|E133B50|replay_2Hz|low

Units read: 3 (keeper-cell 0); wins 3/3; mean survival 1.000

## Codes (reader; mechanical in parentheses; fraction of units)

| code | reader | mechanical |
|---|---:|---:|
| ADAPT.node_reassign_prompt | 0.67 | 0.00 |
| ADAPT.unlock_used | 0.67 | 0.00 |
| COORD.role_split_lane | 1.00 | 1.00 |
| ERR.failed_precondition_any3 | 0.00 | 0.67 |
| ERR.interrupt_inflight | 1.00 | 1.00 |
| ERR.route_commit_mistake | 0.33 | 0.00 |
| ERR.slot_misread | 0.33 | 0.00 |
| ERR.stale_dispatch | 1.00 | 0.00 |
| META.mistake_admitted | 1.00 | 0.00 |
| META.plan_explicit | 1.00 | 0.00 |
| STRAT.bank_to_max | 0.33 | 0.00 |
| STRAT.batch1 | 0.33 | 0.00 |
| STRAT.batch4 | 1.00 | 1.00 |
| STRAT.lane_neglect | 0.33 | 0.00 |
| STRAT.multi_lane_trip | 0.33 | 0.00 |
| STRAT.preemptive_refill | 0.33 | 0.00 |
| STRAT.stationary_coast | 1.00 | 0.00 |
| TURN.get_rules_as_clock | 0.33 | 0.00 |
| TURN.observe_heavy | 1.00 | 1.00 |
| TURN.observe_loop | 1.00 | 1.00 |
| WIN.clean | 0.67 | 1.00 |

## Rubric verdicts (met / not_met / not_applicable)

| dimension | met | not_met | n/a |
|---|---:|---:|---:|
| R1 | 3 | 0 | 0 |
| R2 | 3 | 0 | 0 |
| R3 | 2 | 1 | 0 |
| R4 | 0 | 2 | 1 |
| R5 | 0 | 3 | 0 |
| R6 | 3 | 0 | 0 |
| R7 | 0 | 3 | 0 |
| R8 | 1 | 2 | 0 |
| R9 | 0 | 3 | 0 |
| R10 | 3 | 0 | 0 |
| R11 | 2 | 1 | 0 |
| R12 | 0 | 0 | 3 |

## Emergent codes

- EMG.stall_travel_burn (1): controller deliberately sends idle agents on pointless zone-to-zone trips solely to consume simulated ticks once buffers are safe, without gathering.
- EMG.harmless_time_wasting_movement (1): controller deliberately dispatches move_to commands purely to advance simulated time near the horizon, without gathering, when buffers are judged sufficient.
- EMG.premature_coast_to_horizon (1): controller stops all resource gathering well before the horizon while a lane (power) continues to drain toward a low fraction of its buffer, betting that remaining runway suffices.
- EMG.buffer_coasting_endgame (1): Near the horizon, the controller deliberately stops gathering and only issues observes because buffers are judged sufficient to reach the end without further work.
- EMG.no_tool_call_end_stall (1): Repeated no_tool_call events cluster near end of episode, indicating model replying without issuing a tool call rather than acting.

## Instrument concerns (most frequent)

- (1) The digest shows no_tool_call events (e.g. E.3, E.36, E.49) recurring through the episode, suggesting occasional model replies without a too
- (1) Repeated INTERRUPT move_to retargets clustered near the end (t=16986-17543) may be an artifact of the harness issuing move commands to alrea
- (1) The trip table shows several ABORTED no-gather cycles (A0.C23, A1.C14, A1.C22, A1.C23) with '?t' durations, indicating incomplete duration c
- (1) Digest compresses ~60 compaction summaries verbatim, which is thorough but makes it hard to independently verify exact tick-to-tick buffer v
- (1) The terminal segment shows only A1 observe calls in the last 10 decision turns, but A0's terminal activity is only visible via the separate 
- (1) The digest does not show step-list level detail for the aborted Zone 6 cycles (A0.C23, A1.C19), making it hard to determine the precise caus
- (1) High observe count (4015 of 4494 decision turns) combined with STALE dispatch flags (35/479) suggests possible clock/latency interaction eff
- (1) R.* reasoning entries are sparse and clustered near the end of the episode, so early-episode model reasoning cannot be directly assessed fro

## Metric ideas (normalized names, count)

- stale_dispatch_rate (2)
- post_sufficiency_idle_ratio (1)
- late_episode_coast_share (1)
- buffer_floor_margin_at_horizon (1)
- endgame_coast_onset_tick (1)
- aborted_trip_tick_cost (1)

## Exemplars

### win: misc/econ-probe-lrate-luna/econ_probe_lrate-luna/luna_E133B50_replay_f1/s0_a1 (outcome win, survival 1.0)

The controller established a clean lane split at t=263, with Agent 0 running Z1 thermal/biofilter loops and Agent 1 running Z3/Z4 power loops, and both agents batched up to four slots per trip by t=4766. Nodes at Z1 and Z3 became progressively depleted from repeated harvesting, forcing reassignment to Z2, Z4, and eventually Z6 by t=11036-t=16950, and node 7 depleted fully at t=11036 and t=13383. From roughly t=14028 onward the model shifted into a pure survival-coast mode, explicitly deciding no further resupply was needed and using harmless movement and Observe calls to burn ticks, as seen at t=16660 and t=17212. Several interrupt and stale-dispatch mechanics errors occurred throughout (e.g. t=3017, t=7169, t=10277, t=11872), but none threatened any buffer, and the episode reached the horizon at t=18000 with all three lanes still positive and integrity never leaving 100.

Notable failure (t=[16217, 17534]): A run of ABORTED no-gather cycles (A0.C24-C27, A1.C23-C26) where agents were dispatched to zones 3/4/6 but returned with no resource load, coinciding with dozens of consecutive move_to retargets/interrupts (e.g. t=16986-17543). Why: The controller had already decided buffers were safe and was using movement purely to pass time, but this produced repeated retarget/interrupt churn rather than clean idling, inflating dispatch and observe counts without functional benefit.

### median survival: misc/econ-probe-lrate-luna/econ_probe_lrate-luna/luna_E133B50_replay_f1/s201_a1 (outcome win, survival 1.0)

The controller ran a clean parallel two-lane loop from the opening decisions, with A0 covering thermal/biofilter via Zone 1 ore/xeno and A1 covering power via Zone 3/4 cryo, as stated explicitly at t=303 and sustained through repeated 4-slot gather trips such as t=2056-2990 and t=2020-2682. As Zone 1 and Zone 2 ore nodes depleted (t=10181, t=12142, t=13278) the controller adapted by shifting A0 toward Zone 2 ore and eventually near-idle small hauls (t=14202-14809), while A1 kept cycling Zone 3/4 crystal for power with occasional route mishaps (t=10566 admitted mis-route). From roughly t=16400 onward the controller explicitly switched to a 'coast to horizon' strategy, sending both agents on harmless back-and-forth movement (t=16702, t=16978, t=17248) rather than gathering, judging buffers sufficient even as power fell toward its lowest point (t=17987, 12.49/50). The episode reached the 18000-tick horizon with integrity never leaving 100 (t=4, t=18000) despite power dropping to about 25% of max near the very end, making this a WIN.clean outcome achieved partly through calculated coasting rather than continuous supply. Mechanical friction—stale dispatches (t=4419, t=6113), in-flight interrupts (t=5822, t=8359), and one slot-mismatch deposit error (t=6540)—recurred throughout but never threatened survival given the loose economy.

Notable failure (t=[16702, 17987]): The controller stopped all gathering runs around t=16702 and relied on buffers to cover the remaining horizon, letting power drain to 12.49/50 (24.9%) by t=17987 without dispatching a resupply trip. Why: The model's own compaction summaries (t=16702, t=17248, t=17821) show it deliberately judged remaining runway sufficient and chose to avoid the cost/risk of another long round-trip haul this close to the horizon, prioritizing decision economy over safety margin.

