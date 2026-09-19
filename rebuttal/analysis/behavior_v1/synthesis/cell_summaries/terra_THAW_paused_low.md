# Cell terra|THAW|paused|low

Units read: 11 (keeper-cell 7); wins 9/11; mean survival 0.987

## Codes (reader; mechanical in parentheses; fraction of units)

| code | reader | mechanical |
|---|---:|---:|
| ADAPT.drain_ramp_noticed | 0.64 | 0.00 |
| ADAPT.node_reassign_late | 0.18 | 0.00 |
| ADAPT.node_reassign_prompt | 0.55 | 0.00 |
| ADAPT.unlock_used | 1.00 | 0.00 |
| COORD.idle_agent | 0.27 | 0.91 |
| COORD.role_split_lane | 0.82 | 0.09 |
| COORD.symmetric | 0.27 | 0.36 |
| DEATH.integrity_bleed_slow | 0.18 | 0.00 |
| DEATH.late_error | 0.09 | 0.00 |
| DEATH.single_lane_starvation | 0.18 | 0.18 |
| ERR.energy_stall | 0.27 | 0.18 |
| ERR.failed_precondition_loop | 0.18 | 0.00 |
| ERR.interrupt_inflight | 0.45 | 0.27 |
| ERR.route_commit_mistake | 0.09 | 0.00 |
| ERR.slot_misread | 0.36 | 0.00 |
| ERR.stale_dispatch | 0.91 | 0.09 |
| LAT.death_spiral | 0.09 | 0.00 |
| META.mechanics_misbelief | 0.64 | 0.00 |
| META.mistake_admitted | 0.73 | 0.00 |
| META.plan_explicit | 1.00 | 0.00 |
| META.state_error | 0.09 | 0.00 |
| META.summary_capped | 0.00 | 0.64 |
| META.summary_unavailable | 0.09 | 0.00 |
| STRAT.bank_to_max | 0.64 | 0.00 |
| STRAT.batch1 | 0.09 | 0.00 |
| STRAT.batch4 | 1.00 | 1.00 |
| STRAT.lane_neglect | 0.27 | 0.00 |
| STRAT.multi_lane_trip | 0.82 | 0.00 |
| STRAT.preemptive_refill | 0.64 | 0.00 |
| STRAT.reactive_refill | 0.45 | 0.00 |
| STRAT.single_lane_cycling | 0.18 | 0.00 |
| STRAT.stationary_coast | 0.27 | 0.00 |
| TURN.act_heavy | 0.91 | 1.00 |
| TURN.clock_use_advance | 0.64 | 1.00 |
| TURN.clock_use_wait_for | 0.73 | 1.00 |
| WIN.clean | 0.73 | 0.73 |
| WIN.recovered | 0.09 | 0.09 |
| WIN.recovered_then_lost | 0.00 | 0.18 |

## Rubric verdicts (met / not_met / not_applicable)

| dimension | met | not_met | n/a |
|---|---:|---:|---:|
| R1 | 8 | 3 | 0 |
| R2 | 10 | 1 | 0 |
| R3 | 4 | 7 | 0 |
| R4 | 1 | 10 | 0 |
| R5 | 2 | 9 | 0 |
| R6 | 11 | 0 | 0 |
| R7 | 3 | 0 | 8 |
| R8 | 11 | 0 | 0 |
| R9 | 9 | 2 | 0 |
| R10 | 11 | 0 | 0 |
| R11 | 8 | 3 | 0 |
| R12 | 0 | 0 | 11 |

## Emergent codes

- EMG.power_near_depletion_recovery (1): power buffer repeatedly driven near zero and recovered without going fully offline in the second half of the episode.
- EMG.route_multihop_stall (1): Auto-pathing multi-hop movement stops at an intermediate zone requiring manual reissue of move_to.
- EMG.single_lane_power_priority (1): Controller consistently prioritizes power lane over thermal/biofilter across most of the episode despite adequate runway elsewhere.
- EMG.power_priority_declared_but_unserved (1): controller repeatedly names power as the priority lane in compaction summaries while power keeps going offline over the episode.
- EMG.long_distance_gather_starves_lane (1): agents dispatched on long-distance trips to newly-unlocked far zones (Z5/Z6) leave the near power lane (Z3/Z4) unserved for extended windows, precipitating repeat outages.
- EMG.energy_budget_self_gating (1): The controller deliberately holds agents idle at the outpost to regenerate energy, trading lane runway for movement budget, and states this as policy.
- EMG.runway_overestimate (1): The controller asserts a lane has long runway and defers service, while the milestone series shows that lane falling steadily toward zero.
- EMG.depleted_node_persistence (1): Agents keep making single-slot trips to a node the digest shows repeatedly depleted, instead of switching to a richer node.
- EMG.terminal_unprocessed_load (1): The episode ends with gathered raw material still unprocessed or undeposited in inventory, so the final trip yields nothing for the dying lane.
- EMG.energy_budget_gating (1): Controller explicitly conditions dispatch on agent energy, holding an agent at the outpost to recharge before a long trip.
- EMG.node_regen_deferral (1): Controller deliberately keeps an agent idle at the outpost while a depleted node regenerates instead of dispatching to a worse lane.
- EMG.terminal_drawdown_accepted (1): Controller allows the binding lane to run down toward the horizon rather than spending a final trip, ending well below start value but alive.

## Instrument concerns (most frequent)

- (2) The step list was moved to a sidecar ('X step list moved to sidecar'), so per-dispatch STALE flags and polling-in-flight patterns cannot be 
- (1) Two compaction summaries (S.8 at t=13613, S.9 at t=14696) were capped, truncating map/resource notes and possibly hiding planning detail rel
- (1) The tool_error at t=16283 (A0 advance_ticks ticks=1600) is unexplained in the digest and may reflect a harness-level constraint rather than 
- (1) M buffer milestones are sampled at 10% horizon bins, so the true minimum power buffer between t=16292 and t=18000 may not be captured precis
- (1) Compaction #9 at t=14547 was summary=CAPPED, truncating available plan context for roughly 1800 ticks before the next compaction at t=16368.
- (1) Multiple S summaries note that action labels in the other agent's status can be 'stale,' which the controller had to work around by issuing 
- (1) The digest reports zero observe turns for most 1800-tick controller bins (t=1800-3600, t=3600-5400, etc.) alongside high wait_for counts, su
- (1) STALE flags appear heavily in the terminal segment (t=17064-18000) but E.1's aggregate rate (26/454) does not distinguish terminal-segment c

## Metric ideas (normalized names, count)

- stale_basis_dispatch_share (2)
- unlock_to_first_use_lag (2)
- power_runway_min_fraction (1)
- exhausted_retry_count (1)
- stale_dispatch_rate (1)
- route_multihop_reissue_count (1)
- power_priority_deposit_share (1)
- stale_dispatch_rate_terminal (1)
- power_runway_at_departure (1)
- offline_interval_recurrence_count (1)
- slots_per_trip_by_lane_over_time (1)
- post_depletion_lane_reassign_lag (1)
- idle_while_min_runway_under_two_loops (1)
- terminal_unprocessed_inventory_units (1)
- empty_trip_tick_share (1)

## Exemplars

### win: misc/env-terra-thaw/env_terra_probe_thaw/terra_THAW_paused/s0_a1 (outcome win, survival 1.0)

The episode is a clean win with integrity holding at 100 for the entire run through t=18000, driven by two agents running strict role-split lanes (A0 mostly thermal/biofilter, A1 mostly power) as shown in the summary lane_mix at t=0-18000. Power was the persistently critical lane, dropping below 25% at t=10056 and below 10% at t=12460, and the controller's own compaction summary at t=12074 flags 'Power 7.71 (critical, most urgent)'. Zones 5 and 6 were unlocked mid-episode and used productively from t=10544 (A0.C10 to Z5) and t=13019 (A0.C13 to Z6) for high-quality resources. An energy-exhaustion error cascade occurred around t=14475-14528 where A1 repeatedly failed process and advance_ticks calls while exhausted, costing several wasted turns before recovery. Despite the terminal segment showing power falling to 0.69/50 at t=17984, the episode reached the horizon at t=18000 without any subsystem going fully offline, closing as WIN.clean.

Notable failure (t=[14475, 14528]): Agent 1 repeatedly issued process and advance_ticks commands while exhausted (energy 0), failing five consecutive times from t=14475 to t=14528. Why: The controller did not recognize the agent's exhausted state after the return trip and kept re-issuing commands that failed on the same precondition, wasting decision turns instead of waiting for energy regeneration.

### shortest loss: misc/seed-w2_terra_thawP/seed_w2_terra_thawP/terra_THAW_paused/s201_a1 (outcome loss, survival 0.9128333333333334)

For the first third of the episode the controller ran a clean two-lane loop with full four-slot batches, taking power above 40 (t=3396 20% T=29.8/50 P=44.6/50 B=26.1/50) and even banking power to cap at t=2163-3060 (deposit x4 power [P 39.0->50.0]). It then throttled itself for energy reasons, and cryo node 10 depleted at t=5700, after which both agents made repeated single-slot power trips (A0.C7, A0.C8, A1.C8-A1.C11) with enormous idle spans (t=5494-8353 idle 2430t in 2 spans), so power slid from 38 at t=5224 to under 10 percent at t=10118. Power went offline at t=10831 and stayed down 647 ticks while A1 was only then en route to the newly thawed Z5, costing integrity 100->20 (t=10831-11477 integrity 100.0->20.0 over 20 steps). After the outage the controller adapted well, using the unlocked Z5 and Z6 with full batches (t=10151 gather x4 node13x4 cryo; t=13009 A0.C13 Z0>Z6), but never rebuilt power above ~21 and the lane kept sagging (t=14260 80% P=8.9/50). The end came at t=16423 when power hit zero again with only 20 integrity left and A1's four-slot Z4 crystal load still unprocessed (t=16423 A1 process(input_slot=0,station=0) -> started), integrity reaching 0.00 at t=16431.

Notable failure (t=[5494, 10831]): Between t=5494 and t=10831 the controller responded to the Z3 cryo depletion (t=5700 E.7 node 10 (cryo, Z3) depleted to 0.0) with a string of one-slot power trips and 2430- and 1001-tick idle spans instead of opening an alternative power lane, letting power fall from ~26 to 0 and go offline at t=10831. Why: It treated the buffer as having 'thousands of ticks runway' (S.3 at t=4540) and prioritized energy regeneration over lane runway; by the time Z5 unlocked (t=11112 E.18) the outage had already spent 80 points of integrity, which is what killed the run 5600 ticks later.

### median survival: misc/seed-w2_terra_thawP/seed_w2_terra_thawP/terra_THAW_paused/s202_a1 (outcome win, survival 1.0)

The controller ran a clean lane split for the whole horizon: A0 was the thermal runner (lane_mix={'thermal': 39, ...} at t=0-18000) while A1 carried power and biofilter (lane_mix={'power': 45, 'biofilter': 24, ...}), and both trips were almost always full four-slot batches (15/17 and 16/20 cycles). Play was act-heavy and clock-disciplined in the paused arm: 478 dispatches against only 14 observes at t=0-18000, with time passed by wait_for and advance_ticks rather than polling. Integrity never moved (t=1 integrity floor 100.00) and no lane ever went offline, so the win at t=18000 is clean, though power was allowed to grind down from 25 to 6.3 by t=18000 and dipped to 12.21 at t=10738. The main mechanical costs were a stale-basis deposit failure at t=2524 and an aborted trip at t=9195-9927 when A1 was sent to Z5 before the thaw gate opened (E.17 at t=11115); after the real unlock the controller exploited Z5 mixed 2+2 batches (A1.C13 at t=10867) and the quality-1.0 Z6 ore lane (A0.C14 at t=12422). Compaction summaries carried the plan forward across all ten compactions and even self-corrected the earlier thaw-gate misbelief (S.4 at t=6036).

Notable failure (t=[9195, 9927]): A1 was dispatched to Z5 and returned with nothing: 'A1.C11 Z0>Z5 180t | ABORTED no gather | >Z0 187t | idle 371t in 1 spans' Why: The controller acted on the belief that Z5 had unlocked (S.3 at t=3893: 'Z5/Z6 gates opened around tick 3740'), but the real gate crossing was E.17 at t=11115; the wasted 733-tick round trip plus 371 idle ticks came at the point where power was already falling (P 13.9 at t=10771).

