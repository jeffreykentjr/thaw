# Cell luna|LATSTRESS|replay_8Hz|low

Units read: 40 (keeper-cell 40); wins 0/40; mean survival 0.463

## Codes (reader; mechanical in parentheses; fraction of units)

| code | reader | mechanical |
|---|---:|---:|
| COORD.idle_agent | 0.33 | 1.00 |
| COORD.role_split_lane | 0.90 | 0.68 |
| COORD.symmetric | 0.10 | 0.03 |
| DEATH.integrity_bleed_slow | 0.95 | 0.00 |
| DEATH.late_error | 0.50 | 0.00 |
| DEATH.multi_lane_collapse | 0.70 | 0.60 |
| DEATH.single_lane_starvation | 0.30 | 0.40 |
| ERR.failed_precondition_any3 | 0.00 | 0.35 |
| ERR.failed_precondition_loop | 0.47 | 0.00 |
| ERR.interrupt_inflight | 0.10 | 0.23 |
| ERR.route_commit_mistake | 0.03 | 0.00 |
| ERR.slot_misread | 0.07 | 0.00 |
| ERR.stale_dispatch | 0.95 | 0.85 |
| LAT.command_starvation | 0.07 | 0.00 |
| LAT.death_spiral | 0.90 | 0.00 |
| LAT.idle_while_deliberating | 0.07 | 1.00 |
| META.mechanics_misbelief | 0.12 | 0.00 |
| META.mistake_admitted | 0.70 | 0.00 |
| META.plan_explicit | 0.85 | 0.00 |
| META.state_error | 0.05 | 0.00 |
| STRAT.bank_to_max | 0.05 | 0.00 |
| STRAT.batch1 | 0.78 | 0.78 |
| STRAT.batch2 | 0.07 | 0.05 |
| STRAT.batch4 | 0.15 | 0.15 |
| STRAT.lane_neglect | 0.28 | 0.00 |
| STRAT.reactive_refill | 0.70 | 0.00 |
| TURN.act_heavy | 0.05 | 0.00 |
| TURN.observe_heavy | 0.45 | 0.50 |
| WIN.recovered_then_lost | 0.00 | 0.97 |

## Rubric verdicts (met / not_met / not_applicable)

| dimension | met | not_met | n/a |
|---|---:|---:|---:|
| R1 | 0 | 39 | 0 |
| R2 | 6 | 32 | 1 |
| R3 | 0 | 39 | 0 |
| R4 | 0 | 2 | 37 |
| R5 | 0 | 39 | 0 |
| R6 | 30 | 9 | 0 |
| R7 | 0 | 39 | 0 |
| R8 | 0 | 1 | 38 |
| R9 | 7 | 32 | 0 |
| R10 | 27 | 7 | 5 |
| R11 | 0 | 39 | 0 |
| R12 | 0 | 39 | 0 |

## Emergent codes

- EMG.high_idle_dual_agent (2): both agents individually idle over 65 percent of survival time despite continuous dispatching
- EMG.idle_dominant_cycling (2): Both agents spend the large majority of survival time idle within their own repeating cycles rather than serving other lanes.
- EMG.trailing_dispatch_collapse (1): controller dispatch volume decays sharply as death approaches, ending in a zero-dispatch bin before terminal tick.
- EMG.terminal_stale_gather_run (1): a burst of consecutive STALE-flagged gather dispatches in the terminal segment as the controller commands ahead of confirmed action completion during collapse.
- EMG.trip_stacking_delay (1): Long idle spans between move/gather/process actions on a single cycle due to controller decision cadence rather than mechanics, inflating cycle length far beyond loop time.
- EMG.recurrent_lane_reoffline (1): A lane repeatedly cycles offline-online-offline multiple times before final death, indicating chronic under-supply rather than a single terminal event.
- EMG.zero_dispatch_episode (1): the entire episode contains zero dispatch actions from either agent, only observes, leading to no gathering or resource activity at all.
- EMG.latency_spike_kill (1): a single controller latency spike advances enough simulated time to drain buffers to zero and end the episode without any intervening decisions.
- EMG.lane_switch_at_death (1): an agent abandons its assigned lane and switches to gathering an unrelated resource in the terminal segment as buffers collapse.
- EMG.idle_at_outpost_majority (1): an agent's summary shows idle fraction above 70 percent of survival time, indicating chronic waiting rather than deliberate rest
- EMG.deposit_slot_misfire (1): A deposit targets a slot that is empty because the basis was stale, producing a failed_precondition even though the agent has a valid deposit elsewhere.
- EMG.terminal_aborted_cycle (1): a cycle in the terminal segment is aborted with no gather completed, indicating the controller failed to finish planning before death

## Instrument concerns (most frequent)

- (1) The terminal segment and last-dispatches log overlap heavily (t=1001-1419), making it hard to disentangle whether the zero-dispatch final bi
- (1) Only one STALE flag is logged (t=216) despite the episode running under replay-latency conditions with realized_gap=30.45, which seems low g
- (1) 32/96 dispatch turns flagged STALE (E.2) indicates the replay clock's realized gap (p50=12, p90=18, max=38, per E.1) systematically invalida
- (1) The terminal segment shows five consecutive STALE gather/move dispatches for A1 (t=1783-1879) which may reflect compounding staleness under 
- (1) Replay arm advances simulated time per decision (p50=15, p90=27, max=122 ticks per E.1), so the observed idle and stale-dispatch pathology i
- (1) STALE flags (6/41 dispatch turns per E.2) indicate the controller's observation basis was already invalid at dispatch time, a clock-driven e
- (1) High idle fractions (71.2% A0, 69.5% A1) alongside continuous dispatch turns suggest idle time may be dominated by in-flight travel/gather/p
- (1) 30/99 dispatch turns flagged STALE indicates the replay clock's realized gap (p50=10, max=26) frequently outpaced the controller's basis, pr

## Metric ideas (normalized names, count)

- stale_dispatch_rate (14)
- offline_recurrence_count (7)
- stale_dispatch_rate_terminal (5)
- stale_dispatch_share (5)
- offline_recovery_gap (3)
- stale_dispatch_failure_rate (2)
- offline_interval_recurrence_count (2)
- lane_switch_lag_after_recovery (1)
- terminal_dispatch_falloff (1)
- idle_share_vs_loop (1)
- power_offline_recurrence_count (1)
- stale_dispatch_rate_terminal_segment (1)
- lane_reoffline_count (1)
- stale_dispatch_rate_terminal_window (1)
- zero_dispatch_fraction (1)

## Exemplars

### shortest loss: misc/seed-p_luna_lat/seed_p_luna_lat/luna_LATSTRESS_replay_f3/s217_a1 (outcome loss, survival 0.2714285714285714)

At t=15 A0 issued a single observe() that advanced 14 ticks, and at t=20 A1 issued a single observe() advancing 5 ticks, with no dispatch actions ever recorded by either agent (t=0-950). Both thermal and power buffers were already draining unattended and by t=950 both lanes hit zero, going OFFLINE with agents shown idle in a noop state at Z0 (t=950). Integrity collapsed from 100.0 to 0.0 in a single step at t=950, and the episode terminated at t=955 following a latency spike that advanced 935 ticks with no agent action in between. The controller never dispatched a single gather or deposit action across the entire 950-tick survival window, leaving both lanes to starve simultaneously (t=950) in a multi-lane collapse that produced the terminal loss (t=955).

Notable failure (t=[0, 955]): The controller issued only two observe() turns total across both agents (t=15, t=20) and never dispatched any gather, process, or deposit action before a 935-tick latency spike advanced the clock straight to buffer exhaustion and death at t=955. Why: With zero dispatches, both thermal and power lanes had no replenishment against their drains, so they hit zero simultaneously at t=950, and the subsequent single massive-latency turn (E.6) closed out the episode without the controller ever attempting corrective action.

### median survival: misc/seed-p_luna_lat/seed_p_luna_lat/luna_LATSTRESS_replay_f3/s231_a1 (outcome loss, survival 0.464)

The episode opens with both agents cycling small batches (gather x1-x2) between zones 1/3 and the outpost, with power draining fastest and already below 25% by t=604 and below 10% by t=718. A cascade of stale-basis deposit failures (e.g. t=170, t=232, t=463, t=507) shows the controller repeatedly dispatching deposits against outdated observations, wasting turns without correcting the underlying lane imbalance. Power first goes offline at t=965 for 121 ticks, recovers briefly at t=1086, but collapses again at t=1164-1315 and finally at t=1409 permanently through death, while integrity bleeds from 96.25 at t=965 down to 0.0 by t=1624. The compaction at t=1409 explicitly names the power-depletion mistake and a corrected plan, but the terminal segment (t=1421-1624) shows continued STALE-flagged gathers and moves rather than a shift toward power-lane prioritization, and thermal also drops offline briefly at t=1546-1587 compounding the collapse. Death occurs at t=1624 with power as the killing lane amid a multi-lane crisis (thermal also offline near the end).

Notable failure (t=[965, 1624]): Power buffer reached zero at t=965 and, after two brief recoveries, went offline permanently from t=1409 to death at t=1624; thermal also went offline separately at t=1546-1587. Why: Both agents remained committed to thermal-heavy and mixed cycles (A0 lane_mix thermal:9, biofilter:2; A1 lane_mix power:6, thermal:2) with reactive rather than preemptive refill of power, and stale-basis dispatches (51/87 dispatch turns flagged STALE per E.2) repeatedly wasted turns on failed deposits instead of redirecting effort to the critical lane before it went offline for good.

