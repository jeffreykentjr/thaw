# Cell terra|E133B50|replay_4Hz|low

Units read: 1 (keeper-cell 0); wins 1/1; mean survival 1.000

## Codes (reader; mechanical in parentheses; fraction of units)

| code | reader | mechanical |
|---|---:|---:|
| ADAPT.no_reassign | 1.00 | 0.00 |
| COORD.role_split_lane | 1.00 | 0.00 |
| ERR.failed_precondition_any3 | 0.00 | 1.00 |
| ERR.interrupt_inflight | 1.00 | 1.00 |
| ERR.stale_dispatch | 1.00 | 1.00 |
| META.mechanics_misbelief | 1.00 | 0.00 |
| META.mistake_admitted | 1.00 | 0.00 |
| META.plan_explicit | 1.00 | 0.00 |
| META.summary_unavailable | 1.00 | 1.00 |
| STRAT.batch1 | 1.00 | 0.00 |
| STRAT.batch4 | 1.00 | 1.00 |
| STRAT.multi_lane_trip | 1.00 | 0.00 |
| STRAT.preemptive_refill | 1.00 | 0.00 |
| STRAT.stationary_coast | 1.00 | 0.00 |
| TURN.get_rules_as_clock | 1.00 | 0.00 |
| TURN.observe_heavy | 1.00 | 1.00 |
| TURN.observe_loop | 1.00 | 1.00 |
| WIN.clean | 0.00 | 1.00 |

## Rubric verdicts (met / not_met / not_applicable)

| dimension | met | not_met | n/a |
|---|---:|---:|---:|
| R1 | 1 | 0 | 0 |
| R2 | 0 | 1 | 0 |
| R3 | 1 | 0 | 0 |
| R4 | 0 | 1 | 0 |
| R5 | 0 | 1 | 0 |
| R6 | 1 | 0 | 0 |
| R7 | 0 | 1 | 0 |
| R8 | 0 | 0 | 1 |
| R9 | 0 | 1 | 0 |
| R10 | 0 | 1 | 0 |
| R11 | 1 | 0 | 0 |
| R12 | 0 | 0 | 1 |

## Emergent codes

- EMG.self_corrected_route_belief (1): the model states an incorrect mechanic belief in one summary and corrects it in a later summary based on observed evidence.
- EMG.conservative_coast_estimate (1): the model computes projected end-of-horizon buffer levels under a worst-case drain multiplier to justify ceasing resource trips.

## Instrument concerns (most frequent)

- (1) Compaction summary at t=15516 is unavailable, leaving a gap in the model's stated plan right before the terminal coast phase begins
- (1) The digest's terminal segment (t=17771-18000) only shows agent 0 observing; agent 1's state during the same window is not itemized, limiting
- (1) Multiple no_tool_call events (t=9652-9976, t=14747-14795) suggest tool-call parsing or API hiccups rather than deliberate model behavior, wh

## Metric ideas (normalized names, count)

- stale_dispatch_rate (1)
- coast_margin_ratio (1)

## Exemplars

### win: misc/econ-probe-s3-terra/econ_probe_s3-terra/terra_E133B50_replay_f2/s0_a1 (outcome win, survival 1.0)

The controller established explicit lane roles early (t=881, agent 0 power/agent 1 thermal-later-relabeled) and kept both agents cycling four-slot hauls through most of the mid-game (t=3328-9589 shows repeated gather x4 cycles). Around t=8357 both agents shift to smaller batches (gather x2, x1) as the near nodes (Z1, Z3) deplete faster than they regenerate, producing STALE dispatch flags (t=1711, t=7156) and several interrupted in-flight actions (t=9239, t=10173, t=14191). Despite dozens of no_tool_call events clustered around t=9652-9976 and one unavailable compaction summary at t=15516, buffers never dropped below the mid-20s (t=16194 90% shows T=29.0 P=26.2 B=36.7), and integrity stayed at 100.0 throughout (t=18000). From roughly t=14400 onward the controller recognized sufficient runway and coasted with pure observe polling (t=16917 'no more resource trips to survive through tick 18000'), ending with a long final idle span of 674 ticks (t=14867-15541) and reaching the horizon cleanly at t=18000.

Notable failure (t=[10173, 10198]): A0 issued a process command to the same slot while a prior process was still in flight, interrupting it (t=10173, est end t=10198), and the same agent immediately re-attempted a different slot target moments later (t=10180). Why: The controller's mental model of when it was safe to issue a new process command lagged the true completion time, repeatedly causing self-inflicted interrupts of in-flight actions, wasting processing progress and turns.

