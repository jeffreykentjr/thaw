# Cell luna|E133B50|replay_16Hz|low

Units read: 3 (keeper-cell 0); wins 0/3; mean survival 0.391

## Codes (reader; mechanical in parentheses; fraction of units)

| code | reader | mechanical |
|---|---:|---:|
| COORD.idle_agent | 0.00 | 1.00 |
| COORD.role_split_lane | 1.00 | 0.67 |
| DEATH.integrity_bleed_slow | 0.67 | 0.00 |
| DEATH.late_error | 1.00 | 0.00 |
| DEATH.multi_lane_collapse | 0.33 | 0.00 |
| DEATH.single_lane_starvation | 0.67 | 1.00 |
| ERR.failed_precondition_any3 | 0.00 | 0.33 |
| ERR.failed_precondition_loop | 0.33 | 0.00 |
| ERR.interrupt_inflight | 0.67 | 0.33 |
| ERR.stale_dispatch | 1.00 | 1.00 |
| LAT.death_spiral | 0.33 | 0.00 |
| META.mechanics_misbelief | 0.33 | 0.00 |
| META.mistake_admitted | 1.00 | 0.00 |
| META.plan_explicit | 1.00 | 0.00 |
| STRAT.batch1 | 1.00 | 0.67 |
| STRAT.batch2 | 0.00 | 0.33 |
| STRAT.batch4 | 0.33 | 0.00 |
| STRAT.lane_neglect | 0.33 | 0.00 |
| STRAT.reactive_refill | 1.00 | 0.00 |
| TURN.observe_heavy | 1.00 | 1.00 |
| TURN.observe_loop | 1.00 | 1.00 |
| WIN.recovered_then_lost | 0.00 | 1.00 |

## Rubric verdicts (met / not_met / not_applicable)

| dimension | met | not_met | n/a |
|---|---:|---:|---:|
| R1 | 0 | 3 | 0 |
| R2 | 1 | 2 | 0 |
| R3 | 0 | 3 | 0 |
| R4 | 0 | 0 | 3 |
| R5 | 0 | 3 | 0 |
| R6 | 3 | 0 | 0 |
| R7 | 0 | 3 | 0 |
| R8 | 0 | 0 | 3 |
| R9 | 0 | 3 | 0 |
| R10 | 2 | 1 | 0 |
| R11 | 0 | 3 | 0 |
| R12 | 0 | 0 | 3 |

## Emergent codes

- EMG.repeated_slot_empty_deposit (1): controller repeatedly attempts to deposit from slots that are empty because processing outputs were not tracked correctly across multiple cycles
- EMG.recovered_then_relapsed_offline (1): a lane goes offline, returns online, then goes offline again before death, without the controller closing the gap between the two intervals.
- EMG.terminal_lane_race (1): Two lanes (thermal and power) approach zero simultaneously near death, with agent processing/deposit actions racing the drain but arriving too late for one lane.

## Instrument concerns (most frequent)

- (1) The digest's STALE flags (E.2, and inline STALE tags in X) indicate the harness's clock-driven basis staleness materially caused several fai
- (1) The terminal segment truncates to the last 15 decision turns and last 10 dispatch turns, so earlier context for the final power-offline spir
- (1) The digest's terminal segment shows many observe() calls immediately preceding death (t=5105 to t=5437) without indicating whether these wer
- (1) STALE flags on arrival_bet dispatches (e.g. t=5070 age=116) suggest the controller's basis for decisions was significantly out of date relat
- (1) The realized_gap of 78.98 with cv=0.93 (H line) suggests latency variance itself may be responsible for many STALE flags rather than control
- (1) A0.C6 is an ABORTED cycle with no gather at t=6707-7139, right before death; the digest does not explain whether this was a controller decis

## Metric ideas (normalized names, count)

- stale_dispatch_rate (2)
- lane_recovery_gap (1)
- offline_recovery_margin (1)
- stale_dispatch_rate_terminal (1)
- second_offline_recovery_gap (1)

## Exemplars

### shortest loss: misc/econ-probe-lrate-luna/econ_probe_lrate-luna/luna_E133B50_replay_f4/s201_a1 (outcome loss, survival 0.30622222222222223)

The episode began with steady single-slot gathering trips on both agents, e.g. A0's ore run at t=69-851 and A1's cryo run at t=86-824, but power buffer was already draining fastest per lane rate data. Power first crossed 25% at t=2264 and 10% at t=3553, then went fully offline at t=4166, dropping integrity from 100 to 28.5 by t=4862 (E.5). The controller briefly recovered power at t=4862 (E.9) but the recovery cycle was slow and offline again at t=5263 (E.12), this time with both agents stuck mid-route (A0 R1>Z0@0.83 move:pending, A1 R0 move) rather than actively depositing. Integrity then bled from 28.5 to 0.0 between t=5263 and t=5512 (E.11), ending in death at t=5512 with power cited as the killing lane. Throughout, observe turns dominated decision use (140 of 205 turns) and 18 of 65 dispatches were STALE-flagged, contributing to the slow terminal-segment response seen at t=5105-5512.

Notable failure (t=[5263, 5512]): Power went offline a second time at t=5263 while both agents were mid-transit (A0 R1>Z0@0.83 move:pending, A1 R0 move) rather than positioned to deposit or process, and the controller could not close the gap before integrity reached zero at t=5512. Why: The first power outage at t=4166-4862 had already drained integrity to 28.5; when the buffer emptied a second time with no agent staged at the outpost, the controller had no time buffer left, and the remaining decisions were mostly observes (t=5105, 5153, 5197, 5221, 5263, 5283, 5324, 5347, 5368, 5398, 5437) rather than productive dispatches, so integrity fell the remaining 28.5 points in 249 ticks.

### median survival: misc/econ-probe-lrate-luna/econ_probe_lrate-luna/luna_E133B50_replay_f4/s202_a1 (outcome loss, survival 0.39661111111111114)

The controller split lanes cleanly early on, with A0 servicing thermal/biofilter from Z1 (t=53-2138) and A1 servicing power from Z3 (t=65-835), consistent with the S.1 plan stated at t=2119. Power first went critical at t=1902 and dropped offline for 479 ticks at t=5251-5730, which the S.3 summary at t=6318 explicitly flags as having caused an integrity drop to ~51 that never recovered. As the episode neared its end, both lanes converged toward zero at nearly the same time: power went offline again at t=6831 and thermal followed at t=7038, producing a multi-lane collapse (E.20, n_offline 1->2) that integrity could not survive. A stale arrival-bet process dispatch at t=6926 (age=56 ticks) delayed the final thermal deposit until t=7081, by which point thermal had already been offline since t=7038, and the episode ended in a loss at t=7139 with integrity at 0.00.

Notable failure (t=[6831, 7139]): Power went offline a second time at t=6831 and thermal followed at t=7038, producing overlapping lane failures (n_offline reaching 2) while both agents were mid-transit (A0 Z1 move, A1 Z0 process:pending) rather than positioned to intervene. Why: The controller had already burned integrity from the first power outage (t=5251-5730) and, per the S.3 summary at t=6318, was aware thermal was 'extremely critical' but could not close the gap before the second failure cascaded, reflecting cumulative runway mismanagement across both lanes simultaneously rather than a single dispatch error.

