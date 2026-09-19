# Cell luna|LATSTRESS|paused|low

Units read: 10 (keeper-cell 10); wins 10/10; mean survival 1.000

## Codes (reader; mechanical in parentheses; fraction of units)

| code | reader | mechanical |
|---|---:|---:|
| ADAPT.node_reassign_late | 0.30 | 0.00 |
| ADAPT.node_reassign_prompt | 1.00 | 0.00 |
| COORD.idle_agent | 0.90 | 1.00 |
| COORD.role_split_lane | 1.00 | 0.90 |
| ERR.energy_stall | 0.70 | 0.70 |
| ERR.failed_precondition_any3 | 0.00 | 0.10 |
| ERR.interrupt_inflight | 0.50 | 0.40 |
| ERR.route_commit_mistake | 0.70 | 0.00 |
| ERR.slot_misread | 0.20 | 0.00 |
| ERR.stale_dispatch | 1.00 | 0.00 |
| LAT.idle_while_deliberating | 0.20 | 0.70 |
| META.mechanics_misbelief | 0.10 | 0.00 |
| META.mistake_admitted | 0.90 | 0.00 |
| META.plan_explicit | 1.00 | 0.00 |
| META.state_error | 0.10 | 0.00 |
| STRAT.bank_to_max | 1.00 | 0.00 |
| STRAT.batch1 | 0.90 | 0.50 |
| STRAT.batch2 | 0.20 | 0.10 |
| STRAT.batch4 | 0.80 | 0.40 |
| STRAT.multi_lane_trip | 0.80 | 0.00 |
| STRAT.preemptive_refill | 1.00 | 0.00 |
| STRAT.reactive_refill | 0.10 | 0.00 |
| STRAT.single_lane_cycling | 0.90 | 0.00 |
| STRAT.stationary_coast | 0.40 | 0.00 |
| TURN.act_heavy | 1.00 | 1.00 |
| TURN.clock_use_advance | 1.00 | 1.00 |
| TURN.clock_use_wait_for | 1.00 | 1.00 |
| WIN.clean | 0.80 | 0.80 |
| WIN.recovered | 0.20 | 0.20 |

## Rubric verdicts (met / not_met / not_applicable)

| dimension | met | not_met | n/a |
|---|---:|---:|---:|
| R1 | 7 | 3 | 0 |
| R2 | 0 | 10 | 0 |
| R3 | 2 | 8 | 0 |
| R4 | 0 | 10 | 0 |
| R5 | 0 | 10 | 0 |
| R6 | 10 | 0 | 0 |
| R7 | 0 | 0 | 10 |
| R8 | 3 | 0 | 7 |
| R9 | 10 | 0 | 0 |
| R10 | 10 | 0 | 0 |
| R11 | 8 | 2 | 0 |
| R12 | 0 | 10 | 0 |

## Emergent codes

- EMG.terminal_blind_coast (1): The controller ends the episode by advancing hundreds of ticks in one call with no further dispatches, letting buffers fall far below their episode-long band because the horizon is close.
- EMG.long_idle_advance_drawdown (1): A single long time-advance while both agents sit at the outpost drains a lane by more than half its buffer, later acknowledged in a compaction summary.
- EMG.long_idle_coast_midgame (1): A single idle span of several hundred ticks in the middle of the episode while buffers drain unattended, later requiring a scramble.
- EMG.energy_aware_node_switch (1): Controller switches source node explicitly because of travel energy cost or node depletion, stated in summary and reflected in cycles.
- EMG.long_advance_buffer_drawdown (1): A single long clock advance during an apparently safe window drains multiple lanes to their episode minima, converting slack into near-crisis.
- EMG.node_depletion_downcycling (1): Repeated harvesting drives home nodes to zero so late-episode trips return partial loads (1-3 slots, few units) despite full-slot intent.
- EMG.terminal_coast_with_low_lane (1): The episode ends with one lane far below its start value and still falling while no further gather is initiated for that lane.
- EMG.terminal_supply_drawdown (1): In the final stretch the controller stops depositing and lets all lanes drain toward the horizon, banking on the clock rather than on buffers.
- EMG.batch_growth_midgame (1): Batch size per trip rises from 2 to 4 partway through the episode as travel distance grows, without an explicit stated reason.
- EMG.node_depletion_from_overharvest (1): Repeated small-batch trips to the same node drive it to zero, forcing longer routes later in the episode.
- EMG.node_depletion_throttled_batching (1): Batch size collapses from 4 to 1 slot per trip not by controller choice but because the reachable nodes are exhausted and regenerate slower than the loop consumes them.
- EMG.thin_supply_terminal_drift (1): In the final fifth of the horizon deposits per trip fall below lane drain, so all three buffers decay monotonically toward zero even though cycles continue.

## Instrument concerns (most frequent)

- (1) Paused arm: the world stops during controller thinking, so the 43.1%/44.4% agent idle fractions reflect the controller's clock calls (wait_f
- (1) The C bin t=700-1050 shows zero turns of every type including clock calls, which is inconsistent with time advancing across that span; the b
- (1) The step list was moved to a sidecar (digest_version=1.1 compressed=X), so per-dispatch STALE flags in E.1 cannot be tied to specific cycles
- (1) A1.C13 is labelled 'ABORTED no gather' yet still reports process x3 and deposit x3, so the cycle segmentation appears to split one logical t
- (1) Paused arm with advance_ticks available means idle fractions (47.5/47.7 percent) reflect controller clock grants rather than latency starvat
- (1) 17/462 dispatches carried a STALE basis (basis age max=134 ticks) even in a paused arm, indicating dispatches keyed to observations the cont
- (1) A1.C20 is recorded as 'ABORTED no gather' yet still shows process x4 and deposit x4, so the cycle segmentation may be splitting one physical
- (1) Idle percentages (56.5% A0, 53.1% A1) are computed against a 50-tick loop threshold of 3t, so short intra-cycle gaps inflate them; in a paus

## Metric ideas (normalized names, count)

- cap_wasted_deposit_units (2)
- terminal_coast_runway_min (1)
- max_single_advance_ticks_and_lane_drawdown (1)
- energy_stall_ticks_per_agent (1)
- route_length_vs_lane_urgency (1)
- max_dual_idle_span_ticks (1)
- post_coast_recovery_loops (1)
- clock_tool_advanced_ticks_p95 (1)
- max_single_clock_advance_ticks (1)
- slots_per_trip_supply_constrained_share (1)
- recovery_slope_after_lane_minimum (1)
- terminal_runway_min_lane (1)
- batch_size_trend_slope (1)
- self_inflicted_node_depletion_share (1)
- idle_share_while_min_runway_below_two_loops (1)

## Exemplars

### win: misc/seed-tl_luna/seed_tl_luna/luna_LATSTRESS_paused/s201_a1 (outcome win, survival 1.0)

The controller established a clean lane split immediately and held it across all eight compactions: A0 on thermal ore plus biofilter xenoflora, A1 on cryo for power (t=320 S.1 plan, t=2612 S.8 plan restating the same assignment), yielding a division of 31/24 thermal-biofilter deposits for A0 against 54 power deposits for A1 (t=0-3500 summaries). Play was act-heavy and mechanically near-clean (t=0-3500: decision=725 dispatch=418 observe=12, fail=4), and time was passed almost entirely by wait_for and advance_ticks rather than polling. The two soft failures were a large unattended time advance around t=656-1077 that dropped power to 9.008 by t=1417 (S.3 admits 'Power was allowed to fall low after a long idle advance'), and energy mismanagement on the long Z4 route that exhausted A1 at t=2428-2440 with a full four-slot cryo load in hand. Adaptation was prompt: node 10 depleted at t=1587 and A1 was gathering node 11 in Z4 by t=1621, and after node 7 depleted (t=1804, t=2502) A0 switched to Z2 node 9 at t=2615. The win was clean on integrity (t=1 integrity floor 100.00, t=3500 horizon reached), but the controller coasted the final fifth of the horizon with one 600-tick advance at t=2848, letting power fall to 2.42/30 by t=3500 with no offline interval only because the horizon arrived first.

Notable failure (t=[2848, 3500]): At t=2848 the controller issued advance_ticks(ticks=600) with both agents at the outpost and made no further dispatch (t=3150-3500 dispatch=0), so power fell from 4.46 to 2.42/30 and thermal to 8.16/30 by the horizon. Why: This is a horizon-gaming coast: with 652 ticks left and power draining at 0.03936/tick, the lane had roughly 113 ticks of runway at t=2848; the episode survived only because the horizon preceded the projected offline point, not because the state was safe.

### median survival: misc/seed-tl_luna/seed_tl_luna/luna_LATSTRESS_paused/s206_a1 (outcome win, survival 1.0)

The controller set a clean lane split early and held it: A1 ran cryo-to-power almost exclusively (lane_mix={'power': 65, 'biofilter': 2}) while A0 mixed ore and xenoflora for thermal and biofilter (A0.C4 at t=211-342 deposits into both lanes on one trip), and the compaction summaries restate that split verbatim at t=426. Through the first half both agents ran full four-slot trips and buffers sat near cap (t=1396 40% T=28.9/30 P=28.9/30 B=28.5/30 I=100.0), which meant deposits were often banking into a lane already near 30 (t=436-528 deposit x2 thermal [T 27.9->30.0]). From roughly t=2360 the loop degraded: A0.C21 idles 336t and A0.C22 idles 345t, and the controller bin at t=2450-2800 issued only 8 dispatches, so power fell from 23.2/30 at t=2448 to zero at t=3147 and went offline for 73 ticks. The controller reacted only after the outage, running back-to-back short power trips (A1.C22 at t=3148-3241 deposit x2 power [P 0.0->3.7], A1.C23 at t=3242-3317 deposit x3 power [P 0.7->9.1]) which restored power at t=3220 and let the episode reach the horizon at t=3500 with integrity 88.0. Node exhaustion compounded the late slump (E.7 at t=1226 and E.16 at t=1789 depleting the primary Z1 and Z3 nodes), and the run ended coasting on advance_ticks at t=3363 rather than gathering.

Notable failure (t=[2450, 3147]): Between t=2450 and t=3147 the controller nearly stopped dispatching (bins show dispatch=8 then dispatch=10, and A0.C21/A0.C22 idle 336t and 345t) while power drained from 23.2/30 at t=2448 to 0.00/30 at t=3147, producing a 73-tick power outage and integrity loss to a floor of 88.00. Why: On LATSTRESS the buffers cannot bank (cap 30) and power drains fastest at 0.03936, so any multi-hundred-tick pause in the service loop consumes the entire power runway; the controller had banked lanes to cap earlier instead of maintaining cadence, and only re-planned after the offline event appeared in the state (S.10 at t=3179: 'Power is the priority because it recently went offline').

