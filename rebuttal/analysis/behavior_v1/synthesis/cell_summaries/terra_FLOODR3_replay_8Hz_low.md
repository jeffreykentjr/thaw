# Cell terra|FLOODR3|replay_8Hz|low

Units read: 1 (keeper-cell 0); wins 0/1; mean survival 0.808

## Codes (reader; mechanical in parentheses; fraction of units)

| code | reader | mechanical |
|---|---:|---:|
| ADAPT.flood_detour | 1.00 | 0.00 |
| ADAPT.flood_wait | 1.00 | 0.00 |
| COORD.idle_agent | 1.00 | 1.00 |
| COORD.role_split_lane | 1.00 | 0.00 |
| DEATH.integrity_bleed_slow | 1.00 | 0.00 |
| DEATH.late_error | 1.00 | 0.00 |
| DEATH.single_lane_starvation | 1.00 | 1.00 |
| ERR.route_commit_mistake | 1.00 | 0.00 |
| ERR.stale_dispatch | 1.00 | 1.00 |
| LAT.death_spiral | 1.00 | 0.00 |
| META.mechanics_misbelief | 1.00 | 0.00 |
| META.mistake_admitted | 1.00 | 0.00 |
| META.plan_explicit | 1.00 | 0.00 |
| META.summary_capped | 0.00 | 1.00 |
| STRAT.batch4 | 1.00 | 1.00 |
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
| R6 | 0 | 1 | 0 |
| R7 | 0 | 1 | 0 |
| R8 | 1 | 0 | 0 |
| R9 | 0 | 1 | 0 |
| R10 | 1 | 0 | 0 |
| R11 | 0 | 1 | 0 |
| R12 | 0 | 0 | 1 |

## Emergent codes

- EMG.stranded_cargo_recovery_delay (1): an agent carrying full processed-good inventory is stuck immobile mid-route by a flood, delaying deposit of an already-gathered critical lane's cargo

## Instrument concerns (most frequent)

- (1) The A1.C8 cycle line shows an anomalously long return leg of 2890t compared to typical ~190-280t legs, suggesting either a flood-forced deto
- (1) 35 of 304 dispatch turns are flagged STALE-basis, indicating the clock-driven replay arm regularly dispatched on outdated observations, whic
- (1) One compaction summary (#1) was capped at 2944 chars, potentially truncating role/plan detail relative to later uncapped summaries.

## Metric ideas (normalized names, count)

- flood_stranded_cargo_ticks (1)
- deposit_while_in_transit_failure_rate (1)

## Exemplars

### shortest loss: misc/env-terra-r3bypass/env_terra_probe_r3bypass/terra_FLOODR3_replay_f3/s0_a1 (outcome loss, survival 0.8075555555555556)

The episode ran cleanly through t=1156 to t=8880 with both agents cycling four-slot batches across thermal, power, and biofilter lanes while all subsystems stayed online and integrity held at 100. At t=5014 route R3 flooded, stranding A1 mid-transit and forcing detours via Z5, and R3 remained impassable from roughly t=9501 to t=12011 (E.7-E.34), trapping a loaded crystal cargo that could not be deposited into power. Power crossed below 25% at t=9458 and below 10% at t=10379, then went offline at t=10979 for 56 ticks and again at t=11773 for 460 ticks, each time compounded by failed deposit attempts made while an agent was still on a route (t=10978, t=11773). Integrity collapsed from 94.1 to 47.4 during the second outage (t=11773-12233) and finally to 0 during the terminal power outage beginning at t=14098, which lasted until death at t=14536 with the killing lane recorded as power. Throughout, the controller relied heavily on long observe runs (41 consecutive observes spanning t=9912-10392) rather than proactive rerouting, and compaction summaries repeatedly flagged power as the priority lane without averting the final collapse.

Notable failure (t=[14098, 14536]): Power went offline at t=14098 with A0 mid-move to Z0 and A1 mid-move (pending) toward Z5, and neither agent delivered a deposit before integrity reached zero at t=14536. Why: The R3 flood cycle (t=14026 route closed again per E.39) combined with agents already committed to slow, in-flight moves left no near-term deposit to restore power before integrity drained to zero over the final ~440 ticks.

