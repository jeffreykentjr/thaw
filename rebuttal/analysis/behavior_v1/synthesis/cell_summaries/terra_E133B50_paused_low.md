# Cell terra|E133B50|paused|low

Units read: 10 (keeper-cell 8); wins 10/10; mean survival 1.000

## Codes (reader; mechanical in parentheses; fraction of units)

| code | reader | mechanical |
|---|---:|---:|
| ADAPT.no_reassign | 0.10 | 0.00 |
| ADAPT.node_reassign_late | 0.10 | 0.00 |
| ADAPT.node_reassign_prompt | 0.80 | 0.00 |
| COORD.idle_agent | 0.50 | 1.00 |
| COORD.role_split_lane | 0.70 | 0.30 |
| COORD.symmetric | 0.40 | 0.30 |
| ERR.interrupt_inflight | 0.60 | 0.40 |
| ERR.slot_misread | 0.20 | 0.00 |
| ERR.stale_dispatch | 0.90 | 0.00 |
| LAT.idle_while_deliberating | 0.10 | 0.10 |
| META.mechanics_misbelief | 0.60 | 0.00 |
| META.mistake_admitted | 0.70 | 0.00 |
| META.plan_explicit | 1.00 | 0.00 |
| META.summary_capped | 0.00 | 0.40 |
| STRAT.bank_to_max | 0.30 | 0.00 |
| STRAT.batch1 | 0.10 | 0.00 |
| STRAT.batch2 | 0.10 | 0.00 |
| STRAT.batch4 | 1.00 | 1.00 |
| STRAT.lane_neglect | 0.10 | 0.00 |
| STRAT.multi_lane_trip | 0.80 | 0.00 |
| STRAT.preemptive_refill | 1.00 | 0.00 |
| STRAT.reactive_refill | 0.10 | 0.00 |
| STRAT.single_lane_cycling | 0.50 | 0.00 |
| STRAT.stationary_coast | 0.70 | 0.00 |
| TURN.act_heavy | 1.00 | 1.00 |
| TURN.clock_use_advance | 0.80 | 1.00 |
| TURN.clock_use_wait_for | 0.80 | 1.00 |
| WIN.clean | 0.90 | 0.90 |
| WIN.recovered | 0.10 | 0.10 |

## Rubric verdicts (met / not_met / not_applicable)

| dimension | met | not_met | n/a |
|---|---:|---:|---:|
| R1 | 9 | 1 | 0 |
| R2 | 8 | 2 | 0 |
| R3 | 4 | 6 | 0 |
| R4 | 6 | 4 | 0 |
| R5 | 3 | 7 | 0 |
| R6 | 10 | 0 | 0 |
| R7 | 2 | 0 | 8 |
| R8 | 2 | 0 | 8 |
| R9 | 8 | 2 | 0 |
| R10 | 10 | 0 | 0 |
| R11 | 9 | 1 | 0 |
| R12 | 0 | 0 | 10 |

## Emergent codes

- EMG.long_haul_lane_commitment (1): an agent repeatedly commits to the same distant node/lane across many consecutive cycles even as another agent covers nearer lanes
- EMG.terminal_slam_advance (1): near the horizon the controller issues large advance_ticks calls that drain a lane sharply just before the win tick
- EMG.node_depletion_cycling (1): the agent repeatedly targets a node that depletes to zero and regenerates, causing partial-slot trips
- EMG.terminal_fast_forward (1): Controller closes the episode by issuing large advance_ticks blocks with no dispatches, coasting on banked buffers to the horizon.
- EMG.node_depletion_aware_lane_switch (1): Controller explicitly tracks node stock/regeneration and defers or redirects trips to a richer node rather than repeating a depleted one.
- EMG.energy_budgeted_dispatch (1): Trips are gated on agent energy recovery at the outpost, producing deliberate idle spans between long hauls.
- EMG.node_depletion_overharvest (1): The controller repeatedly harvests one node until it is exhausted, degrading its own yield per trip before switching lanes or nodes.
- EMG.terminal_coast_with_low_lane (1): In the last stretch of the horizon the controller stops all gathering and lets a lane drift toward its lowest level of the episode, betting the remaining runway covers the horizon.
- EMG.energy_gated_pacing (1): Departures are gated on agent energy thresholds rather than lane runway, producing long deliberate idle spans at the outpost.
- EMG.node_overharvest_self_inflicted (1): The controller repeatedly harvests one slow-regenerating node until it depletes, then throttles its own lane to single-slot trips gated on node regeneration.
- EMG.regen_wait_at_node (1): An agent is parked at the gather zone idling for hundreds of ticks while waiting for the node to regenerate rather than switching lane or node.
- EMG.survival_on_integrity_fumes (1): Episode is won while integrity sits at a near-zero floor for the majority of the remaining horizon, with every lane held just above zero.

## Instrument concerns (most frequent)

- (1) The M buffer milestones are sampled at 10 percent horizon intervals, which may hide short-lived near-offline dips in lanes between samples.
- (1) The digest reports one E.1 aggregate STALE statistic (21/389) but only surfaces a single concrete STALE-flagged failure (E.14) in the event 
- (1) The terminal segment shows the controller using advance_ticks repeatedly (t=15864, t=16864, t=17864) rather than active dispatch, which may 
- (1) The terminal segment shows advance_ticks calls of unusual size (1000, 704 ticks) compressing multiple service loops into single turns, which
- (1) STALE-basis dispatch flags (15/419) at E.1 indicate some fraction of decisions were made on outdated observations, though none of these fail
- (1) The header reports realized_gap=38.21 cv=1.89 even though arm=paused; in a paused arm this gap should not advance the world, so the STALE-ba
- (1) STALE flags here are driven by 268-384 tick travel legs: any dispatch issued from a pre-arrival observation is flagged even when the arrival
- (1) The idle threshold is defined as 25t of a 500t loop, so the reported 24.8 percent / 21.1 percent idle fractions include deliberate energy-re

## Metric ideas (normalized names, count)

- node_depletion_reassign_lag (3)
- energy_gated_idle_share (2)
- stale_basis_dispatch_rate (1)
- lane_commitment_duration (1)
- terminal_advance_drain_ratio (1)
- node_depletion_recovery_lag (1)
- terminal_coast_ticks (1)
- arrival_bet_share (1)
- node_stock_at_dispatch (1)
- yield_per_trip_decay_by_node (1)
- terminal_coast_runway_margin (1)
- interrupt_retarget_yield_loss (1)
- lane_supply_deficit_rate (1)
- node_depletion_induced_batch_shrink (1)
- alternative_node_adoption_lag (1)

## Exemplars

### win: misc/econ-probe-s2-terra-v2/econ_probe_s2-terra-v2/terra_E133B50_paused/s0_a1 (outcome win, survival 1.0)

The episode ran cleanly from t=1 to t=18000 with integrity holding at 100.0 throughout (t=1, t=18000), and both agents settled into distinct lane assignments early, with A1 favoring the power lane via Z3/Z4 cryo runs (t=945-15290) while A0 rotated across thermal and biofilter via Z1 (t=609-12263). A brief interruption occurred at t=1961 when A1's gather was redispatched while one was still in flight, and a stale-basis deposit failure occurred at t=7906 after a process finished before the dispatch basis was refreshed. Node depletions at t=4918 (ore, Z1), t=5400 (xeno, Z1), and t=13791 (cryo, Z4) were absorbed without lane collapse, with agents shifting to alternate nodes such as node 11 at Z4 starting t=5083. By t=15864 thermal first dropped below 25 percent (8.67/50) and by t=18000 power followed (12.39/50), but the episode reached the horizon as a clean win with no offline interval recorded in the M milestones.

Notable failure (t=[7876, 7906]): A1 attempted deposit(target=0,slot=3) which failed with 'slot is empty' because the dispatch basis at t=7876 was stale relative to the process completion at ~t=7906 Why: the controller issued the deposit based on an observation basis that had already been invalidated by the time the action executed, consistent with a stale-dispatch pattern flagged in the event log (E.14) and the episode-wide STALE-basis count of 21/389 dispatch turns (E.1)

### median survival: misc/seed-p_terra_econ/seed_p_terra_econ/terra_E133B50_paused/s214_a1 (outcome win, survival 1.0)

The controller ran a clean, act-heavy paused episode: 389 dispatch turns against only 7 observes, and integrity never left 100 (t=1 'integrity floor 100.00'; t=18000 'horizon reached (win)'). Both agents mostly took four-slot batches (A0 slots/trip={2: 2, 3: 2, 4: 10}, A1 {1: 1, 2: 3, 4: 13}) with an explicit lane split written into compaction #1 at t=1500 ('Agent 0 is mainly the CryoCrystal/power lane (Z3); Agent 1 is mainly Xenoflora/biofilter lane (Z1)'), though in practice both agents served all three lanes, so the split blurred rather than held. Aggressive full-batch harvesting depleted nodes repeatedly (t=4352 node 10 to 0.0, t=9994 node 7 to 0.0, t=13353 node 8 to 0.0), and the controller adapted by switching the power lane to Z4 node 11 within one loop (A0.C6 departs t=5645 for Z4) but then paid 370-tick one-way travel for only 2 FuelRods per stack, which it named as an error at t=16643 ('early inefficient Z4 usage; Z3 is now preferred power source'). Power drifted steadily down from 44.7 at t=3445 to 7.6 at the A0.C13 deposit (t=14085) and thermal fell to 9.31 by t=17739, so the win was earned with thin margins rather than reserves. The last 1300 ticks were pure coast: at t=16739 the controller issued advance_ticks(ticks=1000) with no further gathering, ending at T=8.0/P=14.4.

Notable failure (t=[5645, 14084]): Power was serviced almost entirely from Z4 node 11 (370t each way, q0.8 yielding only 2 FuelRods per 5-unit stack) for roughly 8500 ticks, while the nearer Z3 node 10 (190t each way, q0.9, 3 FuelRods per stack) had regenerated; power sagged to 7.6 at the A0.C13 deposit. Why: The controller treated Z3 as permanently depleted after t=4352 and did not re-check regeneration until late (E.8 shows node 10 regenerated at t=5915 and S.6 at t=12129 records 'Z3 crystal node 10: 27.92/80 q.9 (nearer but lower quantity; Z4 preferred)'), so it spent double travel time per unit of power on the binding lane.

