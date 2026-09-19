# Cell luna|E133|paused|low

Units read: 2 (keeper-cell 0); wins 2/2; mean survival 1.000

## Codes (reader; mechanical in parentheses; fraction of units)

| code | reader | mechanical |
|---|---:|---:|
| ADAPT.node_reassign_prompt | 1.00 | 0.00 |
| COORD.idle_agent | 0.50 | 0.50 |
| COORD.role_split_lane | 1.00 | 1.00 |
| ERR.interrupt_inflight | 1.00 | 0.50 |
| ERR.route_commit_mistake | 0.50 | 0.00 |
| ERR.slot_misread | 0.50 | 0.00 |
| ERR.stale_dispatch | 1.00 | 0.00 |
| META.mistake_admitted | 1.00 | 0.00 |
| META.plan_explicit | 1.00 | 0.00 |
| STRAT.batch4 | 1.00 | 1.00 |
| STRAT.multi_lane_trip | 0.50 | 0.00 |
| STRAT.preemptive_refill | 1.00 | 0.00 |
| STRAT.single_lane_cycling | 0.50 | 0.00 |
| STRAT.stationary_coast | 0.50 | 0.00 |
| TURN.act_heavy | 0.50 | 1.00 |
| TURN.clock_use_advance | 0.50 | 1.00 |
| TURN.clock_use_wait_for | 0.50 | 1.00 |
| TURN.observe_heavy | 0.50 | 0.00 |
| WIN.clean | 0.50 | 1.00 |

## Rubric verdicts (met / not_met / not_applicable)

| dimension | met | not_met | n/a |
|---|---:|---:|---:|
| R1 | 1 | 1 | 0 |
| R2 | 2 | 0 | 0 |
| R3 | 1 | 1 | 0 |
| R4 | 1 | 1 | 0 |
| R5 | 0 | 2 | 0 |
| R6 | 2 | 0 | 0 |
| R7 | 0 | 1 | 1 |
| R8 | 1 | 0 | 1 |
| R9 | 2 | 0 | 0 |
| R10 | 2 | 0 | 0 |
| R11 | 2 | 0 | 0 |
| R12 | 0 | 0 | 2 |

## Emergent codes

- EMG.node_specific_lane_pivot (1): the controller shifts a lane's gather target from a depleting node to an alternate node serving the same lane in response to depletion, as stated in successive compaction summaries.
- EMG.terminal_coast_by_advance (1): The controller ends the episode by issuing large advance_ticks blocks with no dispatches, letting buffers drain unopposed to the horizon.
- EMG.node_depletion_batch_shrink (1): Trip batch size falls from 4 to 1-2 slots late in the episode because the exploited nodes are depleted rather than by controller choice.
- EMG.power_lane_undersupply_trend (1): One lane (power) trends downward across the episode despite dedicated service, ending far below the other lanes without ever going offline.

## Instrument concerns (most frequent)

- (1) The step list was moved to a sidecar (digest_version=1.1 compressed=X) so per-dispatch STALE flags referenced in E.1 could not be individual
- (1) Compaction summaries are self-reported narrative and may not perfectly reflect the underlying buffer state at the same tick; only spot cross
- (1) The 7/401 STALE-basis dispatch flags at t=0 include 5 'arrival bets while basis showed en route', which in a paused arm may be a legitimate 
- (1) Late-episode batch shrink (A0.C14 through A0.C18, t=11737-18000) is driven by node depletion events E.9/E.15/E.18 rather than controller cho
- (1) Node regeneration at t=16860 (E.20/E.21/E.22) restored all three Z1/Z2 nodes exactly during the coast window, so the terminal inaction canno
- (1) E.16 request_retries=1 on wait_for at t=12218 is an infrastructure retry, not a model action.

## Metric ideas (normalized names, count)

- stale_dispatch_rate (1)
- node_depletion_reassignment_lag (1)
- terminal_coast_drain_margin (1)
- batch_shrink_attributable_to_depletion (1)
- lane_service_round_trip_cost (1)

## Exemplars

### win: misc/econ-probe-s1-luna/econ_probe_s1-luna/luna_E133_paused/s0_a1 (outcome win, survival 1.0)

The controller ran a clean two-agent role split from the start, with Agent 0 as the power specialist cycling Z3/Z4 cryo crystal and Agent 1 covering thermal and biofilter from Z1 (t=3-641, t=1412-2454), and this division persisted across all nine compactions through t=15993. A node depletion event at t=4455 (node 10 cryo at Z3 dropping to 0.3) triggered a documented pivot to the richer Z4 node 11 by t=5287-6364, and later a symmetric depletion of Z1's ore/xenoflora nodes (t=10424, t=11437) forced Agent 1 into smaller partial-slot trips (e.g. gather x2 at t=14230-15044). Mechanical friction appeared as stale dispatches basis-invalid at issue time (t=0 E.1: 25/449 dispatch turns flagged STALE) and one clear in-flight interrupt at t=11885 where a gather was redispatched onto an already-running gather. Despite these frictions, all three buffers stayed comfortably above 20% of max throughout (t=1 through t=18000 in the M milestones), integrity never left 100, and the episode reached the horizon at t=18000 as a clean win with no offline interval.

Notable failure (t=[11885, 11899]): A0 gather dispatched while a prior gather was still in flight (est end t=11899), producing an interrupt. Why: The controller issued a redundant dispatch without confirming the in-flight action had resolved, consistent with the broader pattern of stale-basis dispatches (25/449 flagged) that this episode's turn cadence produced.

