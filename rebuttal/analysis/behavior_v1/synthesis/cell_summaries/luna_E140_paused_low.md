# Cell luna|E140|paused|low

Units read: 2 (keeper-cell 0); wins 2/2; mean survival 1.000

## Codes (reader; mechanical in parentheses; fraction of units)

| code | reader | mechanical |
|---|---:|---:|
| ADAPT.node_reassign_prompt | 1.00 | 0.00 |
| COORD.idle_agent | 1.00 | 1.00 |
| COORD.role_split_lane | 1.00 | 1.00 |
| DEATH.integrity_bleed_slow | 0.50 | 0.00 |
| DEATH.single_lane_starvation | 0.50 | 0.00 |
| ERR.energy_stall | 0.50 | 0.00 |
| ERR.interrupt_inflight | 0.50 | 0.50 |
| ERR.stale_dispatch | 0.50 | 0.00 |
| META.mistake_admitted | 0.50 | 0.00 |
| META.plan_explicit | 1.00 | 0.00 |
| STRAT.batch4 | 1.00 | 1.00 |
| STRAT.lane_neglect | 0.50 | 0.00 |
| STRAT.preemptive_refill | 0.50 | 0.00 |
| STRAT.reactive_refill | 0.50 | 0.00 |
| TURN.act_heavy | 0.00 | 1.00 |
| TURN.clock_use_advance | 0.00 | 0.50 |
| TURN.clock_use_wait_for | 0.00 | 1.00 |
| TURN.observe_heavy | 0.50 | 0.00 |
| WIN.clean | 0.50 | 0.50 |
| WIN.recovered | 0.50 | 0.50 |

## Rubric verdicts (met / not_met / not_applicable)

| dimension | met | not_met | n/a |
|---|---:|---:|---:|
| R1 | 1 | 1 | 0 |
| R2 | 2 | 0 | 0 |
| R3 | 1 | 1 | 0 |
| R4 | 0 | 1 | 1 |
| R5 | 0 | 2 | 0 |
| R6 | 2 | 0 | 0 |
| R7 | 2 | 0 | 0 |
| R8 | 0 | 0 | 2 |
| R9 | 1 | 1 | 0 |
| R10 | 2 | 0 | 0 |
| R11 | 1 | 1 | 0 |
| R12 | 0 | 0 | 2 |

## Emergent codes

- EMG.terminal_abort (1): a final cycle at the horizon boundary is dispatched but aborted with no gather because the horizon is reached mid-transit.
- EMG.repeated_lane_reassignment (1): controller reassigns an agent's primary gathering lane multiple times across compaction summaries in response to shifting shortest-runway status

## Instrument concerns (most frequent)

- (1) The STALE-basis summary at t=0 aggregates 6/424 dispatch turns but only one instance (t=5457) is detailed in the event log, limiting per-ins
- (1) A1.C21 has no duration recorded ('Z0>Z4 ?t'), suggesting the trip was truncated by horizon before the transit completed and the harness coul
- (1) The T-table shows A1.C17 as 'ABORTED no gather' at t=17864-18000 with an unknown duration ('?t'), suggesting a truncated terminal cycle not 
- (1) Step list (X) was moved to sidecar and not included in this digest, limiting direct verification of STALE dispatch flags beyond the aggregat

## Metric ideas (normalized names, count)

- power_runway_floor_ratio (1)
- abort_tail_ticks (1)
- trip_duration_vs_lane_drain_ratio (1)
- post_offline_recovery_lag (1)

## Exemplars

### win: misc/econ-probe-s1-luna/econ_probe_s1-luna/luna_E140_paused/s0_a1 (outcome win, survival 1.0)

Agent 0 ran a thermal/biofilter Z1 loop while Agent 1 ran a power loop between Z3 and Z4, a stable role split visible from t=2 through t=17652. Power buffer stayed the tightest lane throughout, dipping under 10 percent at t=7395 and again to near-zero at t=18000 area (P 1.9->13.0 at t=17111), but never reached zero, so the win at t=18000 was clean with integrity holding at 100.0 the whole episode per the t=1 and t=18000 milestone lines. A single failed precondition occurred at t=5457 when Agent 1 tried to gather with a full inventory under a stale basis, and node depletions at t=8418 (cryo, Z3) and t=8498 (ore, Z1) forced Agent 1 to reassign to node 11 in Z4 starting at t=8881. Both agents' final cycles (A0.C16 at t=17654 and A1.C21 at t=17653) were aborted mid-transit as the horizon closed, leaving deposits still climbing to 15/32/59/117 across 2000/4000/8000/final checkpoints.

Notable failure (t=[5457, 5457]): A1 gather(resource_node=8) failed with inventory full under a stale basis that still showed a gather in flight Why: the controller dispatched based on an observation basis from t=5441 that was already invalid by t=5457, producing a precondition failure rather than a productive action

