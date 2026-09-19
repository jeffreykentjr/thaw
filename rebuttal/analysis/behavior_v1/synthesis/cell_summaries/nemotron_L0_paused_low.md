# Cell nemotron|L0|paused|low

Units read: 1 (keeper-cell 0); wins 0/1; mean survival 0.566

## Codes (reader; mechanical in parentheses; fraction of units)

| code | reader | mechanical |
|---|---:|---:|
| COORD.symmetric | 1.00 | 1.00 |
| DEATH.late_error | 1.00 | 0.00 |
| DEATH.single_lane_starvation | 1.00 | 1.00 |
| ERR.energy_stall | 1.00 | 1.00 |
| ERR.failed_precondition_any3 | 0.00 | 1.00 |
| ERR.failed_precondition_loop | 1.00 | 0.00 |
| META.mechanics_misbelief | 1.00 | 0.00 |
| META.summary_unavailable | 1.00 | 1.00 |
| STRAT.batch1 | 1.00 | 1.00 |
| STRAT.reactive_refill | 1.00 | 0.00 |
| TURN.clock_use_advance | 0.00 | 1.00 |
| TURN.clock_use_wait_for | 1.00 | 1.00 |
| WIN.recovered_then_lost | 0.00 | 1.00 |

## Rubric verdicts (met / not_met / not_applicable)

| dimension | met | not_met | n/a |
|---|---:|---:|---:|
| R1 | 0 | 1 | 0 |
| R2 | 0 | 1 | 0 |
| R3 | 0 | 1 | 0 |
| R4 | 0 | 0 | 1 |
| R5 | 0 | 1 | 0 |
| R6 | 1 | 0 | 0 |
| R7 | 0 | 1 | 0 |
| R8 | 0 | 0 | 1 |
| R9 | 0 | 1 | 0 |
| R10 | 0 | 1 | 0 |
| R11 | 0 | 1 | 0 |
| R12 | 0 | 0 | 1 |

## Emergent codes

- EMG.tool_call_malformation_burst (1): a sustained run of extra_tool_call valid=false events on the same agent following the model's failure to close tool call formatting, distinct from no_tool_call.
- EMG.energy_exhaustion_recovery_loop (1): the controller repeatedly retries a blocked process action across multiple advance_ticks calls while an agent regenerates energy, without recognizing the true blocking condition.

## Instrument concerns (most frequent)

- (1) All 5 compaction summaries are 'Summary unavailable.' (t=844,2407,4235,6622,9522), removing a key signal for META coding and possibly harmin
- (1) A long burst of extra_tool_call valid=false failures attributed to 'A-1' (t=844-2213) suggests a tool-call formatting or harness parsing iss
- (1) R.46 and other CTRL thinking entries show garbled/repeated XML-like tool-call fragments (t=594, t=3434), suggesting model output corruption 

## Metric ideas (normalized names, count)

- exhaustion_recovery_wasted_ticks (1)
- summary_unavailable_rate (1)

## Exemplars

### shortest loss: misc/converse-probe-nem-low/converse_probe_nem-low/nemotron_L0_paused/s0_a1 (outcome loss, survival 0.5657777777777778)

The episode opens with clean, symmetric two-lane cycling by both agents through t=2-4235, alternating thermal, power, and biofilter deposits in small 1-slot trips (e.g. t=2-594, t=595-1028). Around t=844-4235 the controller suffers a long run of malformed extra_tool_call failures on agent 1 and repeated no_tool_call turns while five compactions all return 'Summary unavailable' (t=844, t=2407, t=4235, t=6622, t=9522), degrading its situational continuity. Buffers erode steadily through the midgame (t=5033 T=16.1 P=16.0 B=17.3; t=8916 T=1.6 P=2.2 B=10.6), and at t=7892-8228 agent 0 becomes exhausted and the controller loops on advance_ticks and process calls against the exhausted-agent precondition without resolving it. Thermal goes offline at t=9352 and never recovers, integrity bleeds from 100 to 0 by t=10184 (t=9352-9522 and t=9523-10184 declining segments), while power also briefly drops offline at t=9965-9968 before the agents can deposit FuelRod. The episode ends in death at t=10184 with thermal as the killing lane, following the terminal segment's futile process/move cycle from t=9538 onward.

Notable failure (t=[7892, 8228]): Agent 0 becomes exhausted at t=7892 and the controller repeatedly retries process, wait_for, and advance_ticks calls against the exhausted-agent precondition through t=8228, wasting roughly 336 ticks without resolving the blocking condition. Why: The controller misunderstood the energy regeneration threshold needed to unblock the agent, leading to a failed_precondition_loop pattern (advance_ticks x3 with identical args) instead of a decisive wait long enough to restore capacity.

