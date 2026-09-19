# Cell terra|LATSTRESS|paused|low

Units read: 5 (keeper-cell 5); wins 5/5; mean survival 1.000

## Codes (reader; mechanical in parentheses; fraction of units)

| code | reader | mechanical |
|---|---:|---:|
| ADAPT.node_reassign_prompt | 1.00 | 0.00 |
| COORD.idle_agent | 0.80 | 1.00 |
| COORD.role_split_lane | 1.00 | 1.00 |
| ERR.energy_stall | 0.20 | 0.20 |
| ERR.failed_precondition_any3 | 0.00 | 0.20 |
| ERR.interrupt_inflight | 0.80 | 0.60 |
| ERR.route_commit_mistake | 0.20 | 0.00 |
| ERR.slot_misread | 0.40 | 0.00 |
| ERR.stale_dispatch | 1.00 | 0.60 |
| LAT.idle_while_deliberating | 0.40 | 1.00 |
| META.mechanics_misbelief | 0.40 | 0.00 |
| META.mistake_admitted | 1.00 | 0.00 |
| META.plan_explicit | 1.00 | 0.00 |
| META.summary_capped | 0.00 | 0.60 |
| STRAT.bank_to_max | 1.00 | 0.00 |
| STRAT.batch1 | 0.60 | 0.60 |
| STRAT.batch2 | 0.40 | 0.00 |
| STRAT.batch4 | 0.60 | 0.40 |
| STRAT.multi_lane_trip | 1.00 | 0.00 |
| STRAT.preemptive_refill | 1.00 | 0.00 |
| STRAT.single_lane_cycling | 1.00 | 0.00 |
| STRAT.stationary_coast | 1.00 | 0.00 |
| TURN.act_heavy | 1.00 | 1.00 |
| TURN.clock_use_advance | 1.00 | 1.00 |
| TURN.clock_use_wait_for | 1.00 | 1.00 |
| WIN.clean | 0.80 | 0.80 |
| WIN.recovered | 0.20 | 0.20 |

## Rubric verdicts (met / not_met / not_applicable)

| dimension | met | not_met | n/a |
|---|---:|---:|---:|
| R1 | 4 | 1 | 0 |
| R2 | 0 | 5 | 0 |
| R3 | 2 | 3 | 0 |
| R4 | 1 | 4 | 0 |
| R5 | 1 | 4 | 0 |
| R6 | 4 | 1 | 0 |
| R7 | 0 | 0 | 5 |
| R8 | 3 | 0 | 2 |
| R9 | 4 | 1 | 0 |
| R10 | 5 | 0 | 0 |
| R11 | 4 | 1 | 0 |
| R12 | 0 | 5 | 0 |

## Emergent codes

- EMG.terminal_runway_arithmetic (1): Controller explicitly computes remaining-horizon drain against current buffers and deliberately coasts to the horizon on stock rather than resupplying.
- EMG.node_depletion_self_inflicted (1): Repeated maximal harvesting of one node drives its stock below a full batch, forcing later sub-batch trips or a route change.
- EMG.inventory_hoarding_reduces_batch (1): Holding processed goods in slots to avoid cap waste shrinks available slots and caps the next trip's batch size below 4.
- EMG.energy_budget_learning (1): The controller discovers movement energy cost empirically and thereafter gates departures on an energy threshold, trading throughput for avoiding exhaustion stalls.
- EMG.node_depletion_throttle (1): Trip batch size shrinks over the episode because the controller deliberately spares depleted nodes and waits for regeneration rather than gathering full slots.
- EMG.endgame_runway_arithmetic (1): In the final phase the controller computes remaining-horizon demand per lane and sizes one last sortie to just clear it, then fast-forwards.
- EMG.cap_waste_avoidance_timing (1): Controller deliberately delays process/deposit until a lane has drained enough that the output fits under the cap, quantifying the threshold explicitly.
- EMG.terminal_fast_forward (1): Controller ends the episode by chaining large advance_ticks to burn the remaining horizon instead of continuing service cycles.
- EMG.arrival_bet_dispatch (1): Dispatch issued on the bet that an in-flight move/gather will have completed, rather than after confirmation, producing STALE-flagged but usually successful commands.
- EMG.energy_budget_gating (1): The controller withholds dispatches and idles agents at the outpost explicitly to accumulate movement energy before a trip, treating energy rather than buffer runway as the binding constraint.
- EMG.node_depletion_downshift (1): Batch size falls from 4 to 1-2 slots per trip not by choice of policy but because the harvested nodes are stripped and only yield a few units per visit.
- EMG.terminal_blind_advance (1): A single very large advance_ticks near the horizon drains buffers far below normal operating levels, banking on the horizon arriving before any lane goes offline.

## Instrument concerns (most frequent)

- (1) This is a paused arm, yet 52/393 dispatches carry a STALE basis flag with basis age up to 100 ticks (E.1); the staleness therefore arises fr
- (1) Both failed dispatches (E.2 t=66, E.6 t=1462) are the same deposit-into-empty-slot error caused by the harness placing process output in the
- (1) Compaction #7 at t=2393 is summary=CAPPED (2937 chars kept) and its final line is truncated mid-sentence ('buffers drain Power .039'), so an
- (1) The idle fractions in the agent summaries (A0 38.5%, A1 53.3%) use a 3t threshold on a 50t loop and are inflated by deliberate energy-regen 
- (1) The digest's step list was moved to a sidecar (H: 'step list moved to sidecar'), so per-dispatch STALE flags and polling-in-flight pairs cou
- (1) Arm is paused, so the world stops during deliberation; the 42.7/48.6 percent idle fractions and the 810 decision turns cannot be read as lat
- (1) STALE flags appear even in the paused arm (47/483 dispatches, basis age p50=8), which suggests the flag measures observation freshness relat
- (1) The digest is marked 'compressed=X step list moved to sidecar', so per-step dispatch flags and exact failure sequences at t=694-710 are only

## Metric ideas (normalized names, count)

- held_goods_slot_occupancy_at_departure (1)
- self_inflicted_node_depletion_events (1)
- terminal_coast_margin (1)
- cap_waste_deposit_units (1)
- batch_size_decay_slope (1)
- energy_stall_fail_share (1)
- node_regen_wait_idle_ticks (1)
- terminal_buffer_margin (1)
- terminal_coast_lane_drawdown (1)
- cap_waste_wait_idle_share (1)
- stale_dispatch_success_rate (1)
- terminal_blind_advance_ticks (1)
- batch_downshift_vs_node_stock (1)
- energy_gated_idle_share (1)
- stale_basis_success_rate (1)

## Exemplars

### win: misc/seed-tl_terra_p/seed_tl_terra_p/terra_LATSTRESS_paused/s201_a1 (outcome win, survival 1.0)

The controller established a clean lane split almost immediately and held it across all eight compactions: A0 ran Z1 ore/xenoflora for thermal and biofilter while A1 ran cryo for power, stated explicitly at t=1434 as "Agent0 runs Z1 mixed supply: 2 GeothermalOre + 2 Xenoflora per trip." and at t=1580 as "Agent1 is Power supplier." Early play was aggressive and full-batch (t=2-72 "gather x4 node10x4 cryo 20u"), pushing every lane near cap by t=838 ("T=28.7/30 P=29.9/30 B=28.7/30"), after which the controller coasted with long idle spans (A1.C5 at t=721-1391 shows "idle 611t in 4 spans") and let power fall to 12.1 before the t=1392 refill. From t=1922 onward the pattern degraded into small top-off trips that banked lanes to cap (t=2087 "deposit x1 thermal [T 28.2->30.0] deposit x1 biofilter [B 29.1->30.0]"), which self-depleted node7 (t=2187 "node 7 (ore, Z1) depleted to 0.0") and then node9, though A0 reassigned promptly to Z2 at t=2246. The controller adapted correctly to the depleted Z3 crystal node by switching A1 to Z4 with a mid-move retarget at t=1475 ("INTERRUPT A1 move_to retargeted while moving"), and closed the episode with explicit runway arithmetic at t=3088 before coasting via "advance_ticks(ticks=400)" at t=3095 to a clean win at t=3500 with integrity never below 100.

Notable failure (t=[3010, 3500]): The controller deliberately coasted the last ~400 ticks on stock, ending with power at 2.17/30 and thermal at 6.84/30 (t=3495 "advance_ticks(ticks=5) -> finished [T 6.84 P 2.17 B 18.60]"), the only sub-25-percent excursion of the episode. Why: The horizon-arithmetic coast (t=3088 "Thermal remaining after 412 ticks will be ~6.8 and bio ~18.6; Power after processing/deposit will be ~18.2 then ~2 at end, online.") left essentially zero margin for any drain surprise; A0 sat idle with held HeatCells and FilterCompounds rather than topping the lanes, so the win was correct only because drains were static.

### median survival: misc/seed-tl_terra_p/seed_tl_terra_p/terra_LATSTRESS_paused/s203_a1 (outcome win, survival 1.0)

The controller ran a clean lane split for the whole 3500-tick horizon: A1 owned power out of Z3 and later Z4 (t=0-3500 "lane_mix={'thermal': 4, 'biofilter': 3, 'power': 45}") while A0 shuttled ore and xenoflora from Z1 for thermal and biofilter (t=0-3500 "lane_mix={'power': 6, 'biofilter': 19, 'thermal': 23}"), and both plan lanes were restated verbatim across every compaction (t=1333 "A0 is thermal/bio lane"). Play was strongly act-heavy with only 4 observe turns out of 671 decisions and clock control via wait_for and advance_ticks (t=0-3500 "turns: decision=671 dispatch=377 dispatch_all=377 observe=4 clock=288"), and the controller timed deposits to avoid cap waste rather than banking blindly (t=2727 "deposit only once thermal <=27.0"). Batching, however, sat mostly at 2 to 3 slots rather than the DP's 4 (t=0-3500 "slots/trip={1: 3, 2: 10, 3: 7, 4: 1}"), which combined with cap-waste waiting left each agent idle over 40 percent of the episode (t=0-3500 "idle=1593t (45.5% of survival"). Adaptation was prompt when node 10 exhausted at t=1170 ("node 10 (cryo, Z3) depleted to 0.0") and A1's next power trip at t=1352 went to Z4 node11 instead. The only real damage was self-inflicted at the end: after the last cycle the controller fast-forwarded 674 ticks with three advance_ticks calls (t=3226 "advance_ticks(ticks=274) -> finished [T 12.32 P 3.20 B 21.30]"), draining power from 25.8 to 3.2 with no service, a margin-destroying coast that still cleared the horizon at t=3500.

Notable failure (t=[2826, 3500]): After A1's last deposit at t=2819 the controller issued three consecutive advance_ticks (100, 300, 274) to burn the remaining 674 ticks with no gather, process or deposit, and power fell from 25.79 to 3.20/30 (t=3500 "power first < 25% of max (3.20/30)"). Why: Power drain is 0.03936/tick, so 674 unserved ticks cost ~26.5 units against a 30 cap; a modestly worse arithmetic error or one more advance would have taken the lane offline and started integrity bleed, so the win's final margin came from luck in horizon arithmetic rather than maintained safety margin.

