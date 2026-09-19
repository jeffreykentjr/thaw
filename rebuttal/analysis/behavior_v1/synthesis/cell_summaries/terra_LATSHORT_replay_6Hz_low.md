# Cell terra|LATSHORT|replay_6Hz|low

Units read: 5 (keeper-cell 5); wins 5/5; mean survival 1.000

## Codes (reader; mechanical in parentheses; fraction of units)

| code | reader | mechanical |
|---|---:|---:|
| ADAPT.node_reassign_prompt | 0.20 | 0.00 |
| COORD.idle_agent | 0.00 | 1.00 |
| COORD.role_split_lane | 1.00 | 0.60 |
| COORD.symmetric | 0.00 | 0.20 |
| DEATH.integrity_bleed_slow | 0.80 | 0.00 |
| DEATH.multi_lane_collapse | 0.40 | 0.00 |
| DEATH.single_lane_starvation | 0.60 | 0.00 |
| ERR.energy_stall | 0.20 | 0.00 |
| ERR.failed_precondition_any3 | 0.00 | 0.80 |
| ERR.interrupt_inflight | 0.00 | 0.60 |
| ERR.process_off_station | 0.20 | 0.00 |
| ERR.slot_misread | 0.20 | 0.00 |
| ERR.stale_dispatch | 0.00 | 1.00 |
| ERR.stale_dispatch_failed | 1.00 | 0.00 |
| LAT.death_spiral | 0.20 | 0.00 |
| LAT.idle_while_deliberating | 0.00 | 1.00 |
| LAT.recovered_then_relapsed_lane | 0.80 | 0.00 |
| META.mechanics_misbelief | 0.60 | 0.00 |
| META.mistake_admitted | 0.80 | 0.00 |
| META.plan_explicit | 1.00 | 0.00 |
| META.summary_capped | 0.00 | 0.20 |
| STRAT.batch4 | 1.00 | 1.00 |
| STRAT.batch_shrink_under_pressure | 0.80 | 0.00 |
| STRAT.energy_gated_dispatch | 0.20 | 0.00 |
| STRAT.lane_neglect | 0.20 | 0.00 |
| STRAT.long_haul_beyond_runway | 0.20 | 0.00 |
| STRAT.node_overharvest_depletion | 1.00 | 0.00 |
| STRAT.terminal_coast | 0.20 | 0.00 |
| TURN.act_heavy | 0.60 | 0.60 |
| WIN.recovered | 0.80 | 1.00 |

## Rubric verdicts (met / not_met / not_applicable)

| dimension | met | not_met | n/a |
|---|---:|---:|---:|
| R1 | 0 | 5 | 0 |
| R2 | 3 | 2 | 0 |
| R3 | 0 | 5 | 0 |
| R4 | 0 | 3 | 2 |
| R5 | 0 | 5 | 0 |
| R6 | 5 | 0 | 0 |
| R7 | 1 | 4 | 0 |
| R8 | 0 | 0 | 5 |
| R9 | 0 | 5 | 0 |
| R10 | 5 | 0 | 0 |
| R11 | 0 | 5 | 0 |
| R12 | 0 | 0 | 5 |

## Emergent codes

- EMG.high_stale_success_rate (1): A large share of dispatches carry a STALE flag but still succeed, indicating the basis-age gap is systematically large yet often harmless.
- EMG.long_route_deposit_timing_risk (1): The long Z4 power route is chosen and sustained even as power buffer nears zero, creating a self-imposed cadence that cannot outrun drain during the return leg.
- EMG.transit_process_out_of_range (1): agent attempts to process while still mid-transit (route position basis), producing an out-of-range mechanics rejection.
- EMG.repeated_power_micro_outages (1): A single lane cycles offline and back online repeatedly over many short intervals rather than a single sustained outage.

## Instrument concerns (most frequent)

- (1) E.2 reports 186/292 dispatch turns as STALE-basis, a very high rate; several of these produced failed_precondition deposits (E.3, E.6, E.9, 
- (1) The digest's C section shows rising observe counts in the terminal 700 ticks (t=2800-3500) coincident with the power crisis; it is unclear f
- (1) High STALE dispatch rate (174/280) suggests the replay clock's latency-driven basis staleness is pervasive in this arm, though most stale di
- (1) The digest's E.2 stale summary and per-dispatch STALE flags in the step list overlap in coverage but are reported separately, which could do
- (1) High STALE dispatch rate (180/286, t=0-3500) suggests the replay clock's latency-driven basis staleness may be inflating apparent controller
- (1) The digest's E.2 aggregate STALE statistic covers the whole episode without per-window breakdown, making it hard to attribute the terminal o
- (1) 190/284 dispatch turns (E.2) were flagged STALE, indicating the replay-clock latency (p50=9, max=25 ticks per E.1) frequently invalidated th
- (1) High STALE dispatch rate (169/262, basis age p50=22 max=363 ticks) suggests the replay clock advancing per decision made most dispatches act

## Metric ideas (normalized names, count)

- lane_runway_vs_transit_ratio (1)
- stale_basis_deposit_failure_rate (1)
- stale_basis_success_rate (1)
- batch_shrink_recovery_lag (1)
- route_length_vs_lane_runway_ratio (1)
- offline_interval_recurrence_count (1)
- stale_basis_failure_rate (1)
- offline_recurrence_count (1)
- power_outage_recurrence_count (1)
- batch_size_lane_correlation (1)

## Exemplars

### win: misc/seed-p_lshort_r6/seed_p_lshort_r6/terra_LATSHORT_replay_f1/s201_a1 (outcome win, survival 1.0)

The episode maintained a clean thermal/biofilter (agent 0, Z1) versus power (agent 1, Z3/Z4) lane split from t=32 through the end, as stated explicitly in the compaction summary at t=891. Power's runway steadily eroded through the middle of the run, crossing below 25 percent at t=2307 and below 10 percent at t=2628, culminating in three separate offline intervals at t=2901-2980, t=3188-3252 and t=3406-3460 that drove integrity down from 100 to a floor of 68.80 by t=3460. Stale-basis deposit failures recurred at t=182, t=2297, t=2714 and t=2924 due to processing-completion timing mismatches, though these did not by themselves cause the power collapse. Observe turns spiked in the terminal window (t=2800-3500, observe counts rising to 8 then 10 per 350-tick bin) as agent 1 was repeatedly routed to the distant Z4 crystal node under a shrinking power runway, consistent with the long-haul-beyond-runway pattern noted in the t=2681 compaction summary. The episode nonetheless reached the horizon at t=3500 as a win, with power recovering online each time before the horizon closed.

Notable failure (t=[2901, 3460]): Power subsystem went offline three times (t=2901-2980, t=3188-3252, t=3406-3460), driving integrity from 100 down to a floor of 68.80. Why: Agent 1's Z4 crystal-lane round trips (t=1506 onward) took 20-32 ticks outbound and 23-28 ticks return, exceeding the shrinking power runway; deposits arrived only after the buffer had already hit zero, as shown by the repeated 'power OFFLINE (buffer 0.00)' events at t=2901, t=3188, and t=3406.

### median survival: misc/seed-p_lshort_r6/seed_p_lshort_r6/terra_LATSHORT_replay_f1/s203_a1 (outcome win, survival 1.0)

The two agents ran a stable, well-divided two-lane economy from t=36 to t=2578, with agent 0 servicing thermal/biofilter at Z1 and agent 1 servicing power via Z3 then Z4, both consistently batching four slots per trip (e.g. t=36-365, t=1102-1360). As node 10 depleted, the controller's compaction summary at t=1852 explicitly documented switching agent 1 to the larger but farther Z4 node, trading round-trip time for supply, and this longer loop combined with rising drain produced the first power offline interval at t=2778-2856, later relapsing at t=2968-3123 (recovered) and then falling permanently offline from t=3432 to horizon. Thermal also went offline twice near the end (t=3211-3252, t=3382-3432) as batch sizes shrank from 4 to 1 slot per trip (t=2968-3147, t=3148-3268) under pressure. Despite the compounding offline intervals dragging integrity from 100 at t=2778 down to a floor of 34.65 at t=3500, the episode reached the horizon as a win, with the controller staying dispatch-heavy (only 29 observes across 315 decisions) throughout, including in the terminal segment (t=3393-3491).

Notable failure (t=[2968, 3123]): Power went offline a second time for 155 ticks (t=2968-3123) shortly after recovering from its first offline interval (t=2778-2856), while agent 1 was en route gathering at Z3 (t=2968 A1 Z3 gather) rather than returning to deposit. Why: The long Z4 haul chosen at t=1852 to escape node depletion increased round-trip time just as power's runway shrank, and the batch-4 policy kept sending agent 1 out to fill slots rather than making an emergency short trip, so the buffer hit zero again before the return leg completed.

