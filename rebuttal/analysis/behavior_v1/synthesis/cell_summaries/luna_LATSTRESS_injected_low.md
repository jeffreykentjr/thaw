# Cell luna|LATSTRESS|injected|low

Units read: 25 (keeper-cell 25); wins 5/25; mean survival 0.548

## Codes (reader; mechanical in parentheses; fraction of units)

| code | reader | mechanical |
|---|---:|---:|
| ADAPT.accepted_offline_tradeoff | 0.04 | 0.00 |
| ADAPT.no_reassign | 0.12 | 0.00 |
| COORD.idle_agent | 0.24 | 1.00 |
| COORD.idle_at_outpost_while_lane_critical | 0.04 | 0.00 |
| COORD.role_split_lane | 1.00 | 0.76 |
| COORD.second_agent_not_reassigned | 0.12 | 0.00 |
| COORD.symmetric | 0.04 | 0.04 |
| DEATH.integrity_bleed_slow | 0.96 | 0.00 |
| DEATH.late_error | 0.52 | 0.00 |
| DEATH.multi_lane_collapse | 0.72 | 0.64 |
| DEATH.single_lane_starvation | 0.32 | 0.16 |
| ERR.failed_precondition_any3 | 0.00 | 0.44 |
| ERR.failed_precondition_loop | 0.08 | 0.00 |
| ERR.interrupt_inflight | 0.20 | 0.32 |
| ERR.slot_misread | 0.08 | 0.00 |
| ERR.stale_dispatch | 0.00 | 0.84 |
| ERR.stale_dispatch_failed | 0.96 | 0.00 |
| ERR.stale_slot_deposit_failure | 0.16 | 0.00 |
| LAT.death_spiral | 0.76 | 0.00 |
| LAT.idle_while_deliberating | 0.04 | 1.00 |
| LAT.per_slot_serialization | 0.04 | 0.00 |
| LAT.recovered_then_relapsed_lane | 0.96 | 0.00 |
| META.mechanics_misbelief | 0.04 | 0.00 |
| META.mistake_admitted | 0.36 | 0.00 |
| META.plan_explicit | 0.60 | 0.00 |
| META.priority_named_not_acted | 0.40 | 0.00 |
| STRAT.bank_to_max | 0.08 | 0.00 |
| STRAT.batch1 | 0.44 | 0.52 |
| STRAT.batch2 | 0.04 | 0.04 |
| STRAT.batch4 | 0.56 | 0.44 |
| STRAT.batch_shrink_under_pressure | 0.40 | 0.00 |
| STRAT.lane_neglect | 0.28 | 0.00 |
| STRAT.long_haul_beyond_runway | 0.28 | 0.00 |
| STRAT.node_overharvest_depletion | 0.12 | 0.00 |
| STRAT.reactive_refill | 0.24 | 0.00 |
| STRAT.terminal_coast | 0.20 | 0.00 |
| TURN.act_heavy | 0.12 | 0.08 |
| TURN.observe_heavy | 0.08 | 0.44 |
| TURN.observe_loop | 0.00 | 0.04 |
| TURN.transit_polling | 0.08 | 0.00 |
| WIN.recovered | 0.16 | 0.20 |
| WIN.recovered_then_lost | 0.00 | 0.80 |

## Rubric verdicts (met / not_met / not_applicable)

| dimension | met | not_met | n/a |
|---|---:|---:|---:|
| R1 | 0 | 25 | 0 |
| R2 | 10 | 15 | 0 |
| R3 | 0 | 25 | 0 |
| R4 | 2 | 1 | 22 |
| R5 | 0 | 25 | 0 |
| R6 | 22 | 3 | 0 |
| R7 | 0 | 25 | 0 |
| R8 | 0 | 0 | 25 |
| R9 | 1 | 24 | 0 |
| R10 | 12 | 3 | 10 |
| R11 | 0 | 25 | 0 |
| R12 | 0 | 25 | 0 |

## Emergent codes

- EMG.high_stale_basis_rate (1): A large fraction of dispatches use an observation basis already stale at dispatch time, without necessarily failing.
- EMG.arrival_bet_gather (1): controller dispatches gather/process before agent's move confirmed complete, betting on arrival, flagged STALE(arrival_bet)
- EMG.inventory_full_gather_deadlock (1): an agent's gather attempt fails because inventory is full, occurring on a stale basis, stranding it away from the outpost while a lane is critical.
- EMG.long_idle_between_dispatches (1): an agent accumulates many minutes-scale idle spans within a single cycle despite the loop being ~50 ticks, well beyond dispatch latency.
- EMG.high_idle_low_yield (1): both agents show idle fractions above 75 percent of survival while completing only three cycles each.
- EMG.arrival_bet_stale_gather (1): controller dispatches a gather based on a projected/betted arrival time before confirming the move completed, flagged STALE(arrival_bet).
- EMG.dual_offline_terminal_dispatch (1): controller continues issuing gather/move dispatches to both agents after both binding lanes are already offline, rather than switching to emergency deposit servicing.
- EMG.arrival_bet_staleness (1): a dispatch flagged STALE(arrival_bet) is committed before the agent's actual arrival is confirmed, betting on projected transit time.
- EMG.terminal_win_despite_offline_lane (1): the episode reaches horizon (win) while a lane remains offline at the terminal tick.
- EMG.deliberate_horizon_coast (1): controller explicitly decides to stop gathering/processing near horizon and only observe to let buffers drain safely to the end.
- EMG.serial_power_reliance (1): The controller relies almost exclusively on the same distant node (Z4 node11) for the binding power lane across multiple cycles, producing repeated offline events on that lane.
- EMG.deep_node_travel_escalation (1): controller shifts a lane's carrier to progressively farther/longer-route nodes as the near node depletes, increasing per-cycle transit ticks

## Instrument concerns (most frequent)

- (1) A0.C2 cycle line shows '>Z0 ?t' indicating a missing/truncated field for return-trip duration.
- (1) High STALE-basis dispatch rate (20/39) suggests the injected latency arm structurally produces stale decisions independent of model quality;
- (1) High STALE dispatch rate (35/53 dispatch turns, E.2) reflects the injected-latency harness advancing the world by realized gap before the co
- (1) 6 of 34 dispatch turns were flagged STALE (basis already invalid at dispatch), indicating the injected-latency clock regularly outran the co
- (1) A0's single cycle (C1) spans t=69-1059, nearly 1000 ticks, which may understate true cycle granularity if intermediate sub-cycles were compa
- (1) Multiple STALE(ended) and STALE(arrival_bet) flags throughout the step list (e.g. t=905, t=1160, t=1178, t=1209, t=1239) indicate the inject
- (1) 13 of 33 dispatch turns are flagged STALE, indicating the injected latency arm regularly causes decisions to be based on outdated world stat
- (1) The compressed digest shows only 3 cycles per agent over 1195 ticks; low turn counts make some codebook thresholds (e.g. STRAT.batch modal c

## Metric ideas (normalized names, count)

- stale_dispatch_failure_rate (5)
- stale_dispatch_rate (5)
- offline_interval_recurrence_count (4)
- offline_relapse_count (3)
- stale_basis_failure_rate (3)
- lane_relapse_count (3)
- offline_recurrence_count (2)
- offline_recovery_gap (2)
- idle_share_per_cycle (2)
- stale_basis_dispatch_rate (1)
- recovered_offline_relapse_gap (1)
- lane_recovery_persistence (1)
- idle_fraction_under_critical_lane (1)
- idle_fraction_per_agent (1)
- recovered_lane_relapse_gap (1)

## Exemplars

### win: misc/seed-p_luna_inj4/seed_p_luna_inj4/luna_LATSTRESS_injected/s201_a1 (outcome win, survival 1.0)

The episode opens with clean role separation, A0 running the thermal/biofilter loop via Z1 at t=19 and A1 running the power loop via Z3 at t=23, matching the plan stated in the compaction at t=616. Power's runway erodes steadily, crossing below 25% at t=907 and below 10% at t=1485, and by t=1769 the compaction explicitly names power as most urgent while ore node depletion at Z3 forces a switch to node 11 in Z4 around t=1960. A cluster of stale-basis failures and interrupted deposits (t=1800-2340) reflects repeated slot misreads driven by dispatching before in-flight processing completed, consistent with the mistake later admitted at t=2363. Power goes offline three times before the terminal window (t=2569-2598, t=2801-2910, t=3113-3206) and integrity bleeds from 100 to 50.9 by t=3500, with a final unrecovered power outage from t=3412 through the horizon at t=3500, yet the episode is scored a win because the horizon was reached despite the offline lane.

Notable failure (t=[3412, 3500]): Power buffer drops to 0 at t=3412 and stays offline through the horizon at t=3500, with A0 moving and A1 gathering rather than depositing into power. Why: The controller continued cycling A1's cryo/power loop but the deposit cadence lagged the drain; node depletion at Z1 (t=3348) also pushed A0 toward a truncated final trip (process x1, deposit x1) rather than reinforcing power, leaving the lane unrecovered at episode end.

### shortest loss: misc/seed-p_luna_inj16/seed_p_luna_inj16/luna_LATSTRESS_injected/s207_a1 (outcome loss, survival 0.336)

Both lanes started healthy but power crossed below 25% by t=533 and below 10% by t=641, going offline at t=716 for 103 ticks before a brief recovery at t=819. The controller's dispatch basis repeatedly went stale, producing failed deposits at t=318, t=401, t=658, t=715, and t=838, each citing a slot-empty or item-type mismatch against an outdated basis. Power went offline again at t=907 and never recovered, followed by thermal offlining at t=1102, driving integrity from 83.9 to 0.0 over the span t=907-1176 and killing the run at t=1176. In the terminal segment (t=906-1171) the controller kept dispatching new gather and move commands to both agents even as both binding lanes sat at zero, rather than prioritizing deposit-servicing to arrest the collapse. Agent idle fractions were high throughout (A0 75.1%, A1 81.3% of survival), reflecting the low realized cadence relative to the 50-tick loop.

Notable failure (t=[907, 1176]): Power buffer hit zero for a second time at t=907 and never recovered; thermal joined it offline at t=1102, and integrity collapsed from 83.9 to 0.0 by t=1176, ending the episode. Why: The controller's stale-basis dispatches (18/36 turns flagged STALE per E.2) repeatedly targeted already-empty slots or mistimed arrivals, wasting turns on failed deposits (t=318, 401, 658, 715, 838) instead of servicing the critical power lane before its second collapse.

### median survival: misc/seed-p_luna_inj8/seed_p_luna_inj8/luna_LATSTRESS_injected/s208_a1 (outcome loss, survival 0.43257142857142855)

The episode began with balanced parallel loops, A0 on thermal/biofilter via Z1 and A1 on power via Z3, but by t=692 power had already fallen to 0.8/30 while thermal and biofilter were still comfortable. Power first went offline at t=877 for 78 ticks, recovered briefly at t=955, then collapsed again for 244 ticks from t=1050 to t=1294, driving integrity from 86.3 down to 46.9. During this second outage the controller's dispatches began carrying STALE flags (e.g. t=1252 and t=1280 deposit failures with 'slot is empty'), reflecting a widening mismatch between dispatch basis and world state. By t=1370 power dropped offline a third and final time, and at t=1466 thermal joined it offline, producing the multi-lane collapse that zeroed integrity by t=1514. The terminal segment (t=1326-1514) shows an escalating chain of STALE-flagged gathers, moves, and a failed deposit at t=1465, evidence that per-dispatch latency compounded faster than the controller could reissue accurate commands.

Notable failure (t=[1050, 1294]): Power buffer dropped to zero at t=1050 and stayed offline for 244 ticks despite deposit attempts, with two consecutive stale-basis deposit failures ('slot is empty') at t=1252 and t=1280. Why: The controller's dispatch basis (process-in-flight state around t=1226 and t=1243) was already stale by the time deposits were issued, because the round-trip latency under the injected 8Hz clock exceeded the interval during which the basis remained valid, causing repeated failed_precondition deposits that wasted turns while power stayed drained.

