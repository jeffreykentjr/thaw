# Cell terra|E180S150|paused|low

Units read: 1 (keeper-cell 0); wins 1/1; mean survival 1.000

## Codes (reader; mechanical in parentheses; fraction of units)

| code | reader | mechanical |
|---|---:|---:|
| ADAPT.node_reassign_prompt | 2.00 | 0.00 |
| COORD.role_split_lane | 1.00 | 1.00 |
| META.mechanics_misbelief | 1.00 | 0.00 |
| META.plan_explicit | 1.00 | 0.00 |
| STRAT.batch4 | 1.00 | 1.00 |
| STRAT.multi_lane_trip | 1.00 | 0.00 |
| STRAT.preemptive_refill | 1.00 | 0.00 |
| TURN.act_heavy | 0.00 | 1.00 |
| TURN.clock_use_advance | 0.00 | 1.00 |
| TURN.clock_use_wait_for | 0.00 | 1.00 |
| WIN.clean | 0.00 | 1.00 |

## Rubric verdicts (met / not_met / not_applicable)

| dimension | met | not_met | n/a |
|---|---:|---:|---:|
| R1 | 1 | 0 | 0 |
| R2 | 1 | 0 | 0 |
| R3 | 1 | 0 | 0 |
| R4 | 0 | 1 | 0 |
| R5 | 1 | 0 | 0 |
| R6 | 1 | 0 | 0 |
| R7 | 1 | 0 | 0 |
| R8 | 0 | 0 | 1 |
| R9 | 1 | 0 | 0 |
| R10 | 1 | 0 | 0 |
| R11 | 1 | 0 | 0 |
| R12 | 0 | 0 | 1 |

## Emergent codes

- EMG.dynamic_lane_switch_on_depletion (1): an agent switches its gathering node/lane when its primary node depletes, without controller error, based on compaction-stated reasoning

## Instrument concerns (most frequent)

- (1) 32/540 dispatch turns flagged STALE-basis at t=0 (E.1), but no failures resulted; the digest does not show whether any stale dispatch caused
- (1) The step list was moved to a sidecar (compressed=X step list moved to sidecar), so per-step dispatch detail for STALE flags could not be dir

## Metric ideas (normalized names, count)

- lane_reassignment_lag (1)
- terminal_buffer_margin (1)

## Exemplars

### win: misc/econ-probe-terra-e180/econ_probe_terra-e180/terra_E180S150_paused/s0_a1 (outcome win, survival 1.0)

The episode ran a stable two-lane split from the start, with A0 running Z1 mixed ore/xeno trips for thermal and biofilter (t=2-751 onward) while A1 ran Z3 crystal trips for power (t=3-657 onward). When node 10 depleted near t=4035, A1 was reassigned to the farther Z4 node 11 by t=4356-5289, and later A0 shifted from a depleted Z2 ore node (t=13077) back to Z1 ore-only trips by t=13303-18000. Both lanes were kept well above zero throughout, with the buffer milestones never showing any subsystem below 25% after the initial state at t=1, and integrity holding at 100.0 through t=18000. The episode ended in a clean win at t=18000 with power at its lowest reported value (5.7/100) but still online, following the final deposit sequence beginning at t=16241.

Notable failure (t=[15821, 18000]): Power buffer drew down to 5.7/100 by the horizon (t=18000), the lowest of any lane, following the final A1 crystal run and large advance_ticks jumps (t=16336, t=17336) that consumed most of the remaining power buffer. Why: The controller front-loaded deposits earlier but let the final power delivery run close to the wire with large uninterrupted advance_ticks calls, leaving little margin had the horizon been slightly longer.

