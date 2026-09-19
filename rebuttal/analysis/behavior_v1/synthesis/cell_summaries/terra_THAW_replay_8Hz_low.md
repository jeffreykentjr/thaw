# Cell terra|THAW|replay_8Hz|low

Units read: 12 (keeper-cell 8); wins 5/12; mean survival 0.902

## Codes (reader; mechanical in parentheses; fraction of units)

| code | reader | mechanical |
|---|---:|---:|
| ADAPT.drain_ramp_noticed | 0.50 | 0.00 |
| ADAPT.node_reassign_late | 0.08 | 0.00 |
| ADAPT.node_reassign_prompt | 0.42 | 0.00 |
| ADAPT.unlock_used | 0.92 | 0.00 |
| COORD.convergence | 0.08 | 0.00 |
| COORD.idle_agent | 0.00 | 0.75 |
| COORD.idle_at_outpost_while_lane_critical | 0.08 | 0.00 |
| COORD.role_split_lane | 0.75 | 0.33 |
| COORD.second_agent_not_reassigned | 0.08 | 0.00 |
| COORD.symmetric | 0.17 | 0.50 |
| DEATH.integrity_bleed_slow | 0.08 | 0.00 |
| DEATH.late_error | 0.25 | 0.00 |
| DEATH.single_lane_starvation | 0.50 | 0.42 |
| ERR.failed_precondition_any3 | 0.00 | 0.92 |
| ERR.failed_precondition_loop | 0.17 | 0.00 |
| ERR.interrupt_inflight | 0.92 | 0.83 |
| ERR.route_commit_mistake | 0.17 | 0.00 |
| ERR.slot_misread | 0.33 | 0.00 |
| ERR.stale_dispatch | 0.50 | 1.00 |
| ERR.stale_dispatch_failed | 0.33 | 0.00 |
| ERR.stale_slot_deposit_failure | 0.08 | 0.00 |
| LAT.death_spiral | 0.25 | 0.00 |
| LAT.idle_while_deliberating | 0.17 | 0.00 |
| LAT.recovered_then_relapsed_lane | 0.08 | 0.00 |
| LAT.reserve_management | 0.08 | 0.00 |
| LAT.thrash | 0.08 | 0.00 |
| META.mechanics_misbelief | 0.50 | 0.00 |
| META.mistake_admitted | 0.92 | 0.00 |
| META.plan_explicit | 0.92 | 0.00 |
| META.summary_capped | 0.00 | 0.50 |
| STRAT.batch1 | 0.25 | 0.08 |
| STRAT.batch4 | 0.83 | 0.92 |
| STRAT.batch_shrink_under_pressure | 0.08 | 0.00 |
| STRAT.energy_gated_dispatch | 0.08 | 0.00 |
| STRAT.lane_neglect | 0.33 | 0.00 |
| STRAT.long_haul_beyond_runway | 0.17 | 0.00 |
| STRAT.multi_lane_trip | 0.42 | 0.00 |
| STRAT.node_overharvest_depletion | 0.42 | 0.00 |
| STRAT.preemptive_refill | 0.08 | 0.00 |
| STRAT.reactive_refill | 0.50 | 0.00 |
| STRAT.single_lane_cycling | 0.17 | 0.00 |
| STRAT.stationary_coast | 0.17 | 0.00 |
| STRAT.terminal_coast | 0.17 | 0.00 |
| TURN.observe_heavy | 0.75 | 1.00 |
| TURN.observe_loop | 0.67 | 1.00 |
| TURN.polling_inflight | 0.25 | 0.00 |
| TURN.transit_polling | 0.17 | 0.00 |
| WIN.clean | 0.08 | 0.17 |
| WIN.recovered | 0.42 | 0.25 |
| WIN.recovered_then_lost | 0.00 | 0.33 |

## Rubric verdicts (met / not_met / not_applicable)

| dimension | met | not_met | n/a |
|---|---:|---:|---:|
| R1 | 4 | 7 | 0 |
| R2 | 7 | 4 | 0 |
| R3 | 1 | 10 | 0 |
| R4 | 2 | 8 | 1 |
| R5 | 0 | 11 | 0 |
| R6 | 11 | 0 | 0 |
| R7 | 0 | 11 | 0 |
| R8 | 10 | 0 | 1 |
| R9 | 3 | 8 | 0 |
| R10 | 11 | 0 | 0 |
| R11 | 1 | 10 | 0 |
| R12 | 0 | 0 | 11 |

## Emergent codes

- EMG.repeated_offline_recovery (1): a lane cycles offline and back online multiple times before final permanent collapse
- EMG.long_haul_power_undershoot (1): The controller repeatedly sends the power carrier to the most distant high-quality node so that round-trip time exceeds the power lane's remaining runway, driving the lane to zero.
- EMG.terminal_observe_coast (1): In the final stretch the controller deliberately spends all turns on observe to burn simulated time rather than risk any dispatch.
- EMG.forward_staging_before_unlock (1): An agent is parked at a gated zone well before its thaw gate opens so it can gather the instant the gate clears, at the cost of a long idle span.
- EMG.integrity_traded_for_supply (1): Controller knowingly accepts a projected offline interval and integrity loss in order to complete a longer, higher-yield haul.
- EMG.terminal_coast_on_offline_lane (1): In the final stretch the controller lets a lane sit offline and spends turns observing rather than closing the outage before the horizon.
- EMG.action_budget_exhausted_near_win (1): episode ends by decision/turn budget exhaustion rather than integrity loss, with the base still stable at the terminal tick.
- EMG.terminal_no_tool_reply (1): controller submits a no-tool-call reply near the terminal segment while a lane is critically low.
- EMG.critical_lane_recovery_via_far_node (1): controller narrowly averts lane collapse by completing a long-haul trip to a far unlocked node just before or as the lane hits zero
- EMG.late_power_drawdown_accepted (1): controller explicitly accepts a low but positive lane buffer near horizon rather than dispatching another haul
- EMG.wait_and_hoard_at_outpost (1): the controller explicitly holds an idle agent at the outpost rather than dispatching it to a partially depleted lane, waiting for node regeneration or an unlock.
- EMG.late_stage_desperation_haul (1): controller commits to long, energy-costly resource hauls (e.g. Z4) after a lane is already critically low, acknowledging integrity is bleeding but attempting a rescue that arrives too late.

## Instrument concerns (most frequent)

- (1) Large latency-advanced ticks (max=303 per E.1) mean single decisions can jump the world far past critical thresholds, contributing to stale 
- (1) STALE flags on 33/98 dispatches indicate the digest's own basis-tracking is catching cases where the controller's observation was already ou
- (1) Replay arm at 8.0Hz with realized_gap=38.17 and cv=1.31 means every observe advanced 7-11 ticks (E.1 p50=11, max=55); part of the high obser
- (1) 66/444 dispatches had stale observation bases with age p50=30 max=308 ticks (E.2); the three slot-empty deposit failures (E.5, E.7, E.35) ar
- (1) Compaction #1 summary was CAPPED at 2985 chars (E.3/S.1), so early plan content may be truncated; 16 later summaries were ok.
- (1) The step list was moved to a sidecar, so per-dispatch STALE flags and polling-in-flight pairs could not be verified line by line (TURN.polli
- (1) The replay arm at 41.75 realized gap and p50 latency of 11 ticks means each of the 996 observes advanced the world; the 26.5 percent A0 idle
- (1) Several failed preconditions are directly attributed by the digest to expired observation basis ('STALE basis t=11202 showed process in flig

## Metric ideas (normalized names, count)

- stale_dispatch_rate (2)
- round_trip_vs_lane_runway_ratio (2)
- stale_deposit_failure_rate (2)
- terminal_coast_margin (2)
- offline_recurrence_count (1)
- stale_basis_dispatch_share (1)
- terminal_observe_coast_ticks (1)
- far_node_share_after_unlock (1)
- gated_zone_staging_idle_ticks (1)
- dispatch_runway_slack_at_departure (1)
- terminal_offline_observe_share (1)
- stale_dispatch_failure_rate (1)
- stale_basis_deposit_failure_rate (1)
- action_budget_margin_at_critical_lane (1)
- runway_margin_at_departure (1)

## Exemplars

### win: misc/seed-dose_8b/seed_dose_8b/terra_THAW_replay_f3/s203_a1 (outcome win, survival 1.0)

Through the first half the controller ran two four-slot lanes with generous margins, holding power near 37 at t=3597 and t=5395 while thermal and biofilter climbed, and both agents cycled full loads (t=37-984 A0.C1 gather x4, t=2008-2839 A1.C3 gather x4). The strain came from route length: as near nodes depleted (t=8286 node 7 depleted, t=10254 node 8 depleted) the controller shifted to the distant Z4 crystal lane, and successive 378-tick legs at t=13934-15127 and t=12720-13933 delivered only three slots each with power already at 0.7-5.5. Power hit zero at t=15477 while both carriers were still in transit, integrity bled from 100 to 68.40 by t=15783, and the lane came back online at t=15783 only when the returning cargo was processed at the doubled 60-tick offline duration. The controller then explicitly diagnosed the failure (t=15734 "Why emergency happened") and made no further trips, coasting from t=16961 in a 91-turn observe run to reach the horizon at t=18000 with power at 6.4. Mechanics were mostly clean but latency-driven: 66/444 dispatches were stale-basis (t=0 E.2), three deposits failed on slot misreads (t=2697, t=3631, t=13724), and two dispatches interrupted in-flight work (t=9135, t=16790).

Notable failure (t=[13934, 15783]): Both agents were dispatched on long-haul crystal runs (A0 to Z4, 378t each leg, returning with only 3 slots at P 0.7; A1 to Z5) while power runway was under one round trip, so power went offline at t=15477 with A0 still on R3 and A1's move pending, costing 31.6 integrity by t=15783. Why: The controller tracked runway in its summaries (t=14659 "Power drains ~0.0114/tick at this late stage, so will empty in ~355 ticks") but had already committed both carriers to trips longer than that runway; there was no reserve load or nearer node held back to bridge the gap.

### shortest loss: misc/env-terra-thaw/env_terra_probe_thaw/terra_THAW_replay_f3/s0_a1 (outcome loss, survival 0.3968333333333333)

The episode opens with all three lanes healthy at t=19 and both agents running two-slot ore/cryo cycles, but power's runway erodes steadily until it first goes fully offline at t=5137 for 349 ticks. A second offline interval hits at t=6240 for 174 ticks, and integrity, which had held at 100 through t=5137, collapses from 64.5 to 0 between t=6240 and t=7143 as power drops offline a third time at t=6765 and never recovers. Throughout the run the controller shows heavy stale-dispatch behavior (33/98 dispatch turns flagged STALE at t=0-7143) and an observe-heavy pattern including a 12-turn observe run at t=5785-5931 while power buffer sat at 0.00-3.36. Compaction summaries at t=3372 and t=5730 correctly identify power as the critical lane and admit a self-caused interrupt mistake, but the plan is not executed fast enough to prevent the terminal power-lane starvation death at t=7143.

Notable failure (t=[6765, 7143]): Power buffer hit zero for a third and final time at t=6765 while A0 was mid-process and A1 was en route to Z3, and integrity fell from 39.6 to 0.0 by t=7143 with no successful power deposit landing in time. Why: The controller had both agents committed to non-power tasks (A0 processing thermal/biofilter inputs, A1 traveling to gather cryo for power) when the buffer emptied, and by the time A1's late-arriving deposit could occur the offline interval had already run long enough to exhaust integrity, consistent with the death-spiral pattern flagged after the first offline interval at t=5137.

### median survival: misc/seed-p_thaw_8/seed_p_thaw_8/terra_THAW_replay_f3/s212_a1 (outcome action_budget_exhausted, survival 0.9987222222222222)

The controller ran a stable role split for most of the episode, with Agent 0 covering thermal/biofilter and Agent 1 covering power, as stated explicitly at t=1169 ('Agent 0 role: biofilter supply' / 'Agent 1 role: power supply'). Power was chronically the tightest lane, dropping below 25% by t=12757 and below 10% by t=15329, and finally went offline for 399 ticks starting at t=17407 ('power OFFLINE 399t'). The episode shows recurring stale-basis deposit failures (e.g. t=1712, t=3454, t=5681, t=7084, t=16946) caused by the controller depositing before process completion was confirmed, a mechanics misbelief the model itself later half-corrects (t=2361 slot inspection note). Despite the extended power outage, integrity only fell to 59.2 by t=17806 and power recovered by t=17806, allowing the episode to reach the horizon at t=17977 as a win. The final self-reported reasoning at t=17010 claims 'Survived to the 17,000-tick horizon with integrity 100 and all subsystems online,' a false-victory-adjacent statement made while power buffer was near zero and about to go offline.

Notable failure (t=[17407, 17806]): Power buffer hit zero and the subsystem went offline for 399 ticks starting at t=17407, with integrity falling from 100 to 59.2 by t=17806. Why: Power runway had been driven to near-zero repeatedly (t=15329 'power first < 10% of max (4.60/50)') by long-haul trips to distant Z3/Z4/Z5 cryo nodes whose round trips exceeded remaining power runway (t=15624-17109 A1.C16 retarget), and stale-basis deposit failures (e.g. t=16946) delayed the final replenishing deposits until after the buffer had already emptied.

