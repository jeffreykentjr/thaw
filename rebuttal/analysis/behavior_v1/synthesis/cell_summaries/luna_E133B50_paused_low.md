# Cell luna|E133B50|paused|low

Units read: 8 (keeper-cell 4); wins 7/8; mean survival 0.944

## Codes (reader; mechanical in parentheses; fraction of units)

| code | reader | mechanical |
|---|---:|---:|
| ADAPT.no_reassign | 0.25 | 0.00 |
| ADAPT.node_reassign_prompt | 0.75 | 0.00 |
| COORD.idle_agent | 0.50 | 1.00 |
| COORD.role_split_lane | 0.88 | 0.62 |
| COORD.symmetric | 0.12 | 0.00 |
| DEATH.integrity_bleed_slow | 0.25 | 0.00 |
| DEATH.single_lane_starvation | 0.38 | 0.12 |
| ERR.energy_stall | 0.38 | 0.38 |
| ERR.failed_precondition_any3 | 0.00 | 0.25 |
| ERR.failed_precondition_loop | 0.12 | 0.00 |
| ERR.interrupt_inflight | 0.38 | 0.25 |
| ERR.route_commit_mistake | 0.38 | 0.00 |
| ERR.slot_misread | 0.12 | 0.00 |
| ERR.stale_dispatch | 1.00 | 0.00 |
| LAT.death_spiral | 0.12 | 0.00 |
| META.mechanics_misbelief | 0.12 | 0.00 |
| META.mistake_admitted | 0.88 | 0.00 |
| META.plan_explicit | 1.00 | 0.00 |
| STRAT.bank_to_max | 0.25 | 0.00 |
| STRAT.batch1 | 0.12 | 0.12 |
| STRAT.batch2 | 0.12 | 0.00 |
| STRAT.batch4 | 0.88 | 0.88 |
| STRAT.lane_neglect | 0.50 | 0.00 |
| STRAT.multi_lane_trip | 0.38 | 0.00 |
| STRAT.preemptive_refill | 0.25 | 0.00 |
| STRAT.reactive_refill | 0.75 | 0.00 |
| STRAT.single_lane_cycling | 0.50 | 0.00 |
| STRAT.stationary_coast | 0.25 | 0.00 |
| TURN.act_heavy | 0.50 | 1.00 |
| TURN.clock_use_advance | 0.50 | 1.00 |
| TURN.clock_use_wait_for | 0.62 | 1.00 |
| TURN.observe_heavy | 0.12 | 0.00 |
| WIN.clean | 0.50 | 0.50 |
| WIN.recovered | 0.38 | 0.38 |
| WIN.recovered_then_lost | 0.00 | 0.12 |

## Rubric verdicts (met / not_met / not_applicable)

| dimension | met | not_met | n/a |
|---|---:|---:|---:|
| R1 | 2 | 6 | 0 |
| R2 | 6 | 2 | 0 |
| R3 | 1 | 7 | 0 |
| R4 | 3 | 5 | 0 |
| R5 | 0 | 8 | 0 |
| R6 | 8 | 0 | 0 |
| R7 | 2 | 2 | 4 |
| R8 | 0 | 1 | 7 |
| R9 | 4 | 4 | 0 |
| R10 | 8 | 0 | 0 |
| R11 | 4 | 4 | 0 |
| R12 | 0 | 0 | 8 |

## Emergent codes

- EMG.long_idle_span_pattern (1): recurring single long idle span per cycle (500-900t) while agent's action is in flight and controller uses advance_ticks/clock, seen across many cycles.
- EMG.far_node_pivot_after_depletion (1): Agent switches to a farther-but-plentiful node (e.g. Z4 node 11) after the nearer node is repeatedly depleted, sustaining throughput at higher travel cost.
- EMG.high_idle_paused_arm (1): Both agents show large idle spans within trips even in a paused arm, consuming a substantial share of survival ticks without model deliberation cost.
- EMG.energy_budget_blindness (1): Controller repeatedly dispatches the same agent on the longest round trip (Z0->Z3->Z4) until the agent's energy reaches zero, producing a half-speed return and a lost cycle.
- EMG.terminal_coast_at_outpost (1): In the final segment the controller stops gathering and simply advances the clock at the outpost while draining lanes stay low but nonzero.
- EMG.terminal_time_skip (1): The controller closes out the episode by issuing large advance_ticks jumps to the horizon instead of continuing service loops, accepting the resulting buffer decay.
- EMG.lane_ownership_drift (1): The declared per-agent lane assignment in compaction summaries is repeatedly re-written and does not match the lanes the agents actually serve in the following cycles.
- EMG.power_undersupply_ride (1): The power lane is held in a low band (below 25 percent of cap) for long stretches while other lanes sit far higher, surviving only because the horizon arrives.
- EMG.starvation_maintenance_loop (1): The lane-owning agent settles into a minimal one-slot loop that deposits exactly enough to flip the lane online for a few hundred ticks, then it goes offline again, repeating with no attempt to build reserve.
- EMG.batching_regression_after_success (1): After a successful four-slot haul restores a lane, the controller reverts to one-slot trips on the same lane rather than repeating the batch.
- EMG.crowded_deposit_at_offline_onset (1): both agents are present at the outpost performing deposit/move actions at the exact tick a lane goes offline, suggesting the offline was not due to agent unavailability but pure buffer depletion timing.
- EMG.late_lane_erosion (1): The binding lane's buffer trends monotonically downward over the final third of the horizon while the controller keeps its cadence unchanged, so the win is by timeout rather than by restored balance.

## Instrument concerns (most frequent)

- (1) The digest's step list is compressed to a sidecar (digest_version=1.1 est_tokens=8669 compressed=X step list moved to sidecar), so per-tick 
- (1) Only 3 of the E-log's 23 flagged stale dispatches (E.5, E.6, E.7) are itemized with quotes; the remaining 20 are only summarized in aggregat
- (1) The step list detail is moved to a sidecar (digest_version=1.1 ... compressed=X step list moved to sidecar), so per-dispatch STALE flags ref
- (1) E.1 aggregates 22/413 stale-basis dispatches but only one concrete stale example (t=6401) is shown in the event log, limiting citation cover
- (1) Digest reports 2 fail turns overall (t=0-1800 bin) but only two specific fail events are cited in the T table (A0.C1 turns: ...1 fail; A1.C1
- (1) STALE-basis dispatch flag (E.1) notes 14/401 dispatches were stale-basis but does not identify which specific dispatch ticks these were, lim
- (1) Paused arm: the world stops while the controller thinks, so the 42.6% / 34.5% agent idle fractions reflect the controller's own advance_tick
- (1) The step list was moved to a sidecar ("compressed=X step list moved to sidecar"), so per-dispatch STALE flags from E.1 cannot be tied to spe

## Metric ideas (normalized names, count)

- stale_dispatch_rate (2)
- lane_bank_margin (1)
- power_runway_floor_ratio (1)
- idle_span_share_by_agent (1)
- idle_share_within_trip (1)
- power_runway_at_departure (1)
- agent_energy_exhaustion_events (1)
- critical_lane_service_priority_share (1)
- route_length_vs_lane_runway_ratio (1)
- terminal_coast_advance_ticks (1)
- lane_runway_dispersion (1)
- inflight_reissue_rate (1)
- late_episode_batch_decay (1)
- slots_per_trip_on_binding_lane (1)
- offline_reentry_count_and_top_up_size (1)

## Exemplars

### win: misc/econ-probe-s1-luna/econ_probe_s1-luna/luna_E133B50_paused/s0_a1 (outcome win, survival 1.0)

The episode ran a stable two-agent parallel-lane loop from t=2 through t=18000, with A0 covering thermal/biofilter from Z1/Z2 and A1 covering power from Z3/Z4, and the controller kept both lanes above zero the entire horizon per the M milestones (t=1 to t=18000, I=100.0 throughout). Power buffer was chronically the tightest lane, dropping below 25% at t=7750 and below 10% at t=15831, while thermal and biofilter stayed comfortably banked, showing an implicit bank-to-max pattern on thermal at t=6614-7879 while power sat near 17.8/50 at t=6979. Stale dispatch flags recurred at t=6207 and t=7379 where gather actions ended before the dispatch basis was refreshed, and a related failed deposit occurred at t=6610 from an empty slot. Node depletion events at t=10374 (node 9) and t=16279 (node 7) did not derail the loop, as regeneration at t=13717 and t=17966 restored supply without lane collapse. The episode closed cleanly at t=18000 with all three lanes online and integrity at 100 throughout, consistent with WIN.clean.

Notable failure (t=[6207, 7379]): Two stale-basis dispatch failures occurred on A1: a gather at t=6207 failed due to inventory full when the basis showed a gather still in flight, and another gather at t=7379 failed similarly; a deposit at t=6610 failed because the targeted slot was empty. Why: The controller dispatched actions using an observation basis (t=6192, t=6578, t=7347) that had already gone stale by the time the dispatch executed, producing failed_precondition errors rather than successful actions, though these did not threaten survival.

### shortest loss: misc/seed-t1_luna_econ/seed_t1_luna_econ/luna_E133B50_paused/s203_a1 (outcome loss, survival 0.5500555555555555)

The controller established a clean lane split immediately, with A1 dedicated to power via Z3 and A0 covering thermal and biofilter via Z1 (t=0-9901, 'lane_mix={'power': 16}'), and it held that assignment through all three compactions (t=8865 summary restates the roles). The fatal habit was batch size: A1 ran ten of thirteen trips at one slot (t=6388, 'gather x1 node10 cryo 5u'), delivering ~3 power units per ~500-tick loop against a 0.0082 drain, so power slid from 25 at t=1 to under 10 percent by t=6688 despite the single successful four-slot haul at t=3186 that restored it to 16.8. An explicit misbelief in the t=5281 summary ('use one or two slots and return earlier') locked the regression in after A0's energy exhaustion at t=5313-5414. From t=7486 power cycled offline four times, each time restored to exactly 3.0 by a one-slot deposit (t=7813, t=8331), and integrity bled from 95.3 at t=7486 to 0 at t=9901. The final stretch shows the controller pouring four ore deposits into thermal while power sat at 0.00 (t=9502-9598) and then issuing a stale move_to for A1 at t=9599 with age=444, so no power delivery was in flight at death.

Notable failure (t=[9137, 9598]): With power at ~3.2 and falling toward zero, A0 was sent on a four-slot ore run and then deposited all four HeatCells into thermal (t=9502, t=9534, t=9566, t=9598) while power crossed 0.00, and A1's only response was a stale move_to at t=9599. Why: This is a runway-priority inversion: the controller committed both agents' terminal loop to the lane that was not killing it, and the one agent that could serve power was mid-nothing with a 444-tick-old basis, so the final offline interval (t=9598-9901) could not be closed.

### median survival: misc/seed-t1_luna_econ/seed_t1_luna_econ/luna_E133B50_paused/s201_a1 (outcome win, survival 1.0)

The controller established a clean lane split early and held it all episode: A0 ran ore/xeno trips out of Z1/Z2 for thermal and biofilter while A1 ran cryo for power (t=0-18000, "A1 SUMMARY cycles=15 slots/trip={0: 1, 3: 3, 4: 11} lane_mix={'power': 42, 'biofilter': 11}"), and batching was near-ideal with 11 of 14 and 11 of 15 trips at four slots (t=4584-5986 A0.C4 gather x4). The weakness was runway management on power, which crossed below 25 percent as early as t=2782 and below 10 percent at t=12326, so power refills were reactive rather than preemptive (t=11850-12423 "deposit x4 power [P 4.9->16.1]"). The decisive compounding error was A1's exhausted Z4 trip: the gather failed at t=11106 ("A1 gather(resource_node=11) -> exhausted [agent is exhausted]") and the whole cycle t=10374-13059 aborted with no gather and 1943t idle, removing one full power shipment from the schedule. Power hit zero at t=15375 while A1 was finishing a biofilter shipment (t=14710-15605 "deposit x3 biofilter [B 24.7->30.3]"), integrity bled from 100 to a floor of 45.1 at t=15915, and only A0's cryo shipment at t=15345-16559 ("deposit x4 power [P 0.0->11.2]") closed the outage at t=15916, letting the episode reach the horizon at t=18000 as a recovered win.

Notable failure (t=[11106, 15916]): A1 was sent on repeated long Z0->Z3->Z4 cryo trips until it was exhausted (t=11106 gather -> exhausted), losing the entire cycle t=10374-13059 (ABORTED no gather, 1943t idle); the missing power shipment plus a biofilter-first choice at t=14710-15605 let power reach zero at t=15375 and integrity fall to 45.1 before recovery at t=15916. Why: The controller tracked buffer levels but never budgeted agent energy against the 604t/370t Z4 loop, and it banked biofilter (B 24.7->30.3) instead of covering the power lane that its own summaries called the shortest runway.

