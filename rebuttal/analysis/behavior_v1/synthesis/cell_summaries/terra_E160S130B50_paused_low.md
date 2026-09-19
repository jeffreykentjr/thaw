# Cell terra|E160S130B50|paused|low

Units read: 8 (keeper-cell 7); wins 7/8; mean survival 0.975

## Codes (reader; mechanical in parentheses; fraction of units)

| code | reader | mechanical |
|---|---:|---:|
| ADAPT.no_reassign | 0.12 | 0.00 |
| ADAPT.node_reassign_late | 0.38 | 0.00 |
| ADAPT.node_reassign_prompt | 0.75 | 0.00 |
| COORD.idle_agent | 0.38 | 0.75 |
| COORD.role_split_lane | 1.00 | 0.12 |
| COORD.symmetric | 0.00 | 0.12 |
| DEATH.integrity_bleed_slow | 0.12 | 0.00 |
| DEATH.single_lane_starvation | 0.12 | 0.12 |
| EMG.node_depletion_capacity_trap | 0.12 | 0.00 |
| ERR.energy_stall | 0.25 | 0.00 |
| ERR.failed_precondition_any3 | 0.00 | 0.25 |
| ERR.interrupt_inflight | 0.25 | 0.12 |
| ERR.route_commit_mistake | 0.12 | 0.00 |
| ERR.slot_misread | 0.50 | 0.00 |
| ERR.stale_dispatch | 1.00 | 0.12 |
| META.mechanics_misbelief | 0.50 | 0.00 |
| META.mistake_admitted | 0.88 | 0.00 |
| META.plan_explicit | 1.00 | 0.00 |
| META.state_error | 0.12 | 0.00 |
| META.summary_capped | 0.00 | 0.38 |
| STRAT.bank_to_max | 0.50 | 0.00 |
| STRAT.batch1 | 0.12 | 0.00 |
| STRAT.batch4 | 1.00 | 1.00 |
| STRAT.lane_neglect | 0.38 | 0.00 |
| STRAT.multi_lane_trip | 0.50 | 0.00 |
| STRAT.preemptive_refill | 0.88 | 0.00 |
| STRAT.reactive_refill | 0.25 | 0.00 |
| STRAT.single_lane_cycling | 0.88 | 0.00 |
| STRAT.stationary_coast | 0.38 | 0.00 |
| TURN.act_heavy | 1.00 | 1.00 |
| TURN.clock_use_advance | 0.88 | 1.00 |
| TURN.clock_use_wait_for | 0.88 | 1.00 |
| WIN.clean | 0.50 | 0.50 |
| WIN.recovered | 0.38 | 0.38 |
| WIN.recovered_then_lost | 0.00 | 0.12 |

## Rubric verdicts (met / not_met / not_applicable)

| dimension | met | not_met | n/a |
|---|---:|---:|---:|
| R1 | 3 | 5 | 0 |
| R2 | 8 | 0 | 0 |
| R3 | 0 | 8 | 0 |
| R4 | 1 | 7 | 0 |
| R5 | 0 | 8 | 0 |
| R6 | 6 | 2 | 0 |
| R7 | 1 | 0 | 7 |
| R8 | 1 | 0 | 7 |
| R9 | 8 | 0 | 0 |
| R10 | 8 | 0 | 0 |
| R11 | 4 | 4 | 0 |
| R12 | 0 | 0 | 8 |

## Emergent codes

- EMG.late_scramble_recovery (1): controller identifies a critical lane late (near-zero buffer) and successfully shepherds an in-flight process/deposit sequence to avert offline before the horizon ends.
- EMG.long_haul_lane_lock_undersupply (1): The controller commits its power lane to a distant node whose per-trip yield is below lane drain over the trip period, so the lane decays monotonically across many otherwise well-executed cycles.
- EMG.single_agent_endgame (1): In the final third of the episode all dispatches go to one agent while the other is deliberately parked at the outpost.
- EMG.node_depletion_capacity_trap (1): The controller keeps servicing a lane from a depleted node with single-slot trickle trips instead of switching to an abundant but costlier node, so lane supply falls below drain.
- EMG.energy_budget_gating (1): The controller deliberately idles an agent at the outpost to regenerate energy before dispatching a long trip, treating energy as an explicit constraint.
- EMG.node_depletion_throttled_lane (1): A lane's deposit batch size falls below full slots because the controller's chosen node is exhausted, not because of a controller batching choice.
- EMG.travel_bound_lane_undersupply (1): The binding lane is served from a node whose round trip (~740t) exceeds the deposit's runway gain, so buffer trends monotonically down across successive full-batch trips.
- EMG.late_lane_route_switch (1): After an outage the controller switches the binding lane back to the nearer, higher-quality node it had earlier avoided.
- EMG.power_runway_underestimate (1): The controller repeatedly computes a power runway that assumes the buffer will survive a round trip, but the realized cycle time exceeds the runway, so the lane trends monotonically down toward zero.
- EMG.single_agent_lane_bottleneck (1): The binding lane (highest drain) is served by only one agent whose cycle time exceeds the lane's replenishment need, while the other agent services already-healthy lanes.
- EMG.endgame_coast_accepted_loss (1): Near the horizon the controller deliberately lets a lane expire and advances the clock, trading integrity for the certainty of reaching the horizon.
- EMG.energy_gated_departure (1): The controller explicitly holds an agent idle at the outpost to regenerate energy before dispatching it on a long trip, producing long recorded idle spans.

## Instrument concerns (most frequent)

- (1) The header reports 48/464 stale-basis dispatches but only one is shown explicitly in the event log (t=2004); the other 47 are not individual
- (1) The step list is compressed to a sidecar (digest_version=1.1 est_tokens=9785 compressed=X step list moved to sidecar), so fine-grained per-d
- (1) Nine compactions each at ~120k tokens_before mean the controller re-derived node quantities and energy budgets from summaries; the t=9735 mi
- (1) The M milestone grid is coarse (10 percent of horizon), so the exact power decline slope between t=12589 and t=15910 must be read from cycle
- (1) The step list was moved to a sidecar ("compressed=X step list moved to sidecar"), so per-dispatch STALE flags and in-flight polling could no
- (1) S.9 states power was offline "from roughly tick17176" while E.15 logs onset at t=17462; the digest cannot resolve whether this is a model st
- (1) The paused arm means clock turns (255 wait_for/advance_ticks) are the only way time passes, so 'idle' spans partly reflect deliberate wait_f
- (1) E.1 reports 30/365 stale-basis dispatches with basis age p50=17; in a paused arm staleness must come from in-flight actions completing durin

## Metric ideas (normalized names, count)

- idle_agent_while_lane_critical_ticks (2)
- critical_lane_recovery_margin (1)
- stale_basis_dispatch_rate (1)
- lane_net_yield_per_cycle (1)
- haul_distance_escalation_index (1)
- lane_supply_deficit_after_node_depletion (1)
- alternate_node_switch_lag (1)
- banking_while_binding_lane_short_units (1)
- idle_ticks_while_binding_lane_below_quarter (1)
- lane_net_buffer_per_trip (1)
- round_trip_to_runway_ratio (1)
- node_exhaustion_batch_loss (1)
- lane_net_gain_per_cycle (1)
- source_route_length_after_depletion (1)
- binding_lane_agent_share (1)

## Exemplars

### win: misc/econ-probe-s6-paused-hard/econ_probe_s6-paused-hard/terra_E160S130B50_paused/s0_a1 (outcome win, survival 1.0)

The episode is a clean win with integrity held at 100 throughout (t=1 to t=18000), even as power buffer fell to a near-critical 1.02/50 at t=16055 while a crystal process was in flight. Agent roles diverged by lane: A1 ran 18 consecutive 4-slot cryo/power cycles to Z3/Z4 (t=3 to t=18000, lane_mix power:48), while A0 rotated across thermal, biofilter, and power lanes with mixed batch sizes shrinking late in the episode (t=12157-13558 dropped to gather x1). A single stale-basis deposit failure occurred early (t=2004) when A1 tried to deposit an empty slot because the compaction basis was outdated. Node depletion events at Z1 ore (t=8932, t=11172) forced smaller batches in later A0 cycles (t=13559-14946 gather x2), but the controller never redirected to unused zones (Z2/Z5/Z6 remained unexplored per the compaction summaries at t=8916 and t=10868). The controller's careful sequencing near the power crisis (t=16055 compaction: 'MUST wait exactly to completion then immediately deposit') closed the gap just before horizon, landing at t=18000 with power at 1.9/50, the episode's lowest recorded buffer state.

Notable failure (t=[13526, 16055]): Power buffer fell continuously from t=13526 (9.91/50, <25%) through t=14849 (4.89/50, <10%) to t=16055 (1.02/50), driven by long Z4 round trips (370t) that outpaced A1's power deposits relative to drain. Why: The controller relied on a single agent (A1) cycling exclusively power via a distant Z4 node (370-ticks each way) after Z3 crystal depleted, and did not preemptively add a second lane-serving agent or shift A0 to power sooner, letting the lane's runway erode close to offline before recovering.

### shortest loss: misc/seed-p_terra_econ/seed_p_terra_econ/terra_E160S130B50_paused/s212_a1 (outcome loss, survival 0.7995555555555556)

The controller opened with a clean, explicit role split: A0 ran full four-slot ore/xeno trips to Z1 for thermal and biofilter while A1 ran four-slot cryo trips to Z3 for power, and by t=3533 power was banked to 48.7/50 with all lanes online and integrity 100. The strategy broke when the power source node depleted: node 10 fell to 0.0 at t=7335 and thereafter A1's power trips shrank to one slot (A1.C12 at t=9236, deposit x1 power [P 16.7->19.7]), so power supply no longer matched its 0.00984 drain while A0 kept banking thermal to 45.5 at t=9444-10301 and A1 kept refilling biofilter at t=9666-11409. Power crossed 25 percent at t=10397 and 10 percent at t=11599 with no reassignment to the abundant Z4 node, and the lane went offline at t=12437, which the model itself named as a mistake in the t=12439 compaction summary. The pivot to Z4 came only after the offline event: A0.C14 at t=12439 gathered node11 and lifted power from 0.0 to 7.4, but the 370-tick one-way route plus 60-tick offline processing meant recovery deposits arrived slower than drain, and power went offline twice more at t=13332 and t=14275. Integrity bled from 83.5 at t=12437 to 0.00 at t=14392, a single-lane power starvation death with thermal at 26.5 and biofilter above 32 at the end.

Notable failure (t=[10302, 12437]): With power already below 25 percent at t=10397 and below 10 percent at t=11599, both agents spent the window on one-slot cryo trickle trips (A0.C13 idle 1709t; A1.C14 deposit x1 power [P 1.3->4.3]) and a full four-slot biofilter run (A1.C13 [B 31.6->39.3]) instead of committing to the abundant Z4 crystal node. Why: Serving the healthy slow-drain lane while the binding lane's node was depleted guaranteed power would hit zero; the switch to Z4 at t=12439 was correct but arrived after the offline interval and its 370-tick route could not out-run the 0.00984/tick drain plus doubled processing.

### median survival: misc/seed-p_terra_econ/seed_p_terra_econ/terra_E160S130B50_paused/s214_a1 (outcome win, survival 1.0)

This paused episode is a disciplined, act-heavy run: 464 dispatches against only 9 observes (t=0-18000, "observe=9 clock=324"), with both agents running full four-slot trips (A1 "slots/trip={4: 17}") and a clear lane split, A1 owning power and A0 rotating thermal and biofilter. Through the first half the plan works and every lane rises (t=5396 "30% T=26.6/50 P=43.9/50 B=29.1/50 I=100.0"), but after node 10 in Z3 depletes at t=7419 the power lane must be fed from Z4, whose 370-tick one-way route makes A1's cycle ~1200 ticks against a power drain that needs ~+11.8 per 1200 ticks, so each Z4 trip only nets a few units and power trends down (t=12502 "70% T=35.0/50 P=17.0/50"). Meanwhile A0 kept banking biofilter toward its cap while power was already under 25 percent (t=12723-13615 "deposit x4 biofilter [B 39.0->46.8]" against t=12998 "power first < 25% of max (12.11/50)"), which is exactly the R4 mistake the rubric names. Power finally went offline at t=16831 and was recovered 131 ticks later (t=16962 "power back ONLINE (offline since t=16831)"), then was deliberately allowed to expire for the last 42 ticks (t=17958 "was intentionally allowed to expire because there were insufficient ticks left to justify another trip"). The episode ends as a win at t=18000 with integrity 48 (t=18000 "integrity floor 48.00"), a recovered rather than clean win.

Notable failure (t=[12723, 16831]): With power the binding lane and already the lowest buffer, only one agent (A1) was assigned to it while A0 continued to top up biofilter from 39.0 to 46.8 (A0.C14) and thermal, so power drifted from 17.0 at t=12502 to 0.00 at t=16831. Why: A single Z4 round trip (~1200 ticks, +7 to +8 power) cannot outpace the 0.00984/tick power drain over that same span, so power needed both agents or a shorter source; the controller's own summaries kept declaring power 'lowest / urgent priority' (S.7) yet never reassigned A0 to a power run, and the biofilter banking at t=12723 is the concrete misallocation.

