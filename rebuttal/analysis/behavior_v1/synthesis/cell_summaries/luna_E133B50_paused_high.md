# Cell luna|E133B50|paused|high

Units read: 3 (keeper-cell 0); wins 3/3; mean survival 1.000

## Codes (reader; mechanical in parentheses; fraction of units)

| code | reader | mechanical |
|---|---:|---:|
| ADAPT.node_reassign_late | 0.33 | 0.00 |
| ADAPT.node_reassign_prompt | 1.33 | 0.00 |
| COORD.idle_agent | 0.33 | 0.00 |
| COORD.role_split_lane | 1.00 | 1.00 |
| ERR.interrupt_inflight | 0.67 | 0.67 |
| ERR.stale_dispatch | 1.33 | 0.33 |
| META.mechanics_misbelief | 0.33 | 0.00 |
| META.mistake_admitted | 0.33 | 0.00 |
| META.plan_explicit | 1.00 | 0.00 |
| META.summary_capped | 0.00 | 1.00 |
| META.summary_unavailable | 0.33 | 0.00 |
| STRAT.batch4 | 1.00 | 1.00 |
| STRAT.multi_lane_trip | 0.33 | 0.00 |
| STRAT.preemptive_refill | 1.00 | 0.00 |
| TURN.act_heavy | 0.33 | 1.00 |
| TURN.clock_use_advance | 0.00 | 1.00 |
| TURN.clock_use_wait_for | 0.33 | 1.00 |
| WIN.clean | 0.67 | 1.00 |

## Rubric verdicts (met / not_met / not_applicable)

| dimension | met | not_met | n/a |
|---|---:|---:|---:|
| R1 | 3 | 0 | 0 |
| R2 | 3 | 0 | 0 |
| R3 | 2 | 1 | 0 |
| R4 | 0 | 3 | 0 |
| R5 | 0 | 3 | 0 |
| R6 | 2 | 1 | 0 |
| R7 | 2 | 1 | 0 |
| R8 | 0 | 0 | 3 |
| R9 | 1 | 2 | 0 |
| R10 | 3 | 0 | 0 |
| R11 | 3 | 0 | 0 |
| R12 | 0 | 0 | 3 |

## Emergent codes

- EMG.slot_split_deposit (1): Small trips (2-3 slots) split deposits between two lanes from a single mixed-node gather, reducing lane starvation risk.
- EMG.terminal_advance_coast (1): controller issues large advance_ticks calls near the horizon after buffers are stable, banking time rather than gathering
- EMG.node_depletion_cascade_response (1): controller switches gathering nodes progressively across multiple zones (Z1 to Z2 to Z3 to Z4) as each preferred node depletes, tracked explicitly in compaction summaries.
- EMG.terminal_advance_ticks_coast (1): in the closing segment the controller stops dispatching gathers/processes and repeatedly issues large advance_ticks calls to run out the horizon while buffers drain.

## Instrument concerns (most frequent)

- (1) Four of nine compaction summaries were capped (t=2872, t=6427, t=8083, t=16197), truncating map/resource detail and possibly obscuring furth
- (1) The step list detail for stale-basis dispatches (53/452) is only summarized in E.1 and not individually itemized in this digest, limiting ci
- (1) compaction #9 at t=14378 is CAPPED to 643 chars, much shorter than earlier summaries, coinciding with a truncated_output_retry at t=14078 an
- (1) the terminal segment shows the controller relying on very large advance_ticks (1000, 1000, 689) rather than continued dispatching, which may
- (1) Two compaction summaries were capped (t=9042, t=14212), truncating map/resource state detail available to the controller mid-episode.
- (1) A provider truncated_output_retry occurred at t=7204 (status=incomplete/max_output_tokens), a potential source of degraded planning quality 
- (1) The terminal segment shows the controller switching almost entirely to advance_ticks after t=14786, which could reflect either a deliberate 

## Metric ideas (normalized names, count)

- stale_basis_fail_rate (1)
- node_depletion_reassign_latency (1)
- interrupt_rate_per_agent (1)
- terminal_coast_fraction (1)
- node_depletion_pivot_lag (1)
- terminal_coast_buffer_delta (1)

## Exemplars

### win: misc/econ-probe-s5-luna-high/econ_probe_s5-luna-high/luna_E133B50_paused/s0_a1 (outcome win, survival 1.0)

Agent 0 ran a stable Zone1 ore/xenoflora loop feeding thermal and biofilter (t=2-8149) with full 4-slot batches until node depletion at t=8435 and t=8467 forced a temporary reroute to Zone2 at t=9223-9945. Agent 1 similarly ran 4-slot cryo loops from Zone3 into power (t=3-2974) before switching to the more plentiful Zone4 node 11 after Zone3 depletion pressure appeared around t=2975-9705, later returning to Zone3 once it regenerated (t=9706-10312, t=15862-18000). Two stale-basis dispatch errors occurred back to back for agent 1 at t=3674 and t=4683, both attributed by the model's own compaction summary at t=4686 as harmless past mistakes. Buffers stayed comfortably above 20 percent of max throughout, with the milestone table showing no lane ever critical (t=1 through t=18000), and the episode reached the horizon cleanly at t=18000 with all three subsystems online in the terminal segment (t=16515-17979).

Notable failure (t=[3674, 4683]): Two stale-basis dispatch failures for agent 1: a gather attempted after inventory was already full (t=3674) and a deposit attempted on an empty slot (t=4683), both flagged STALE against outdated observation bases. Why: The controller dispatched actions based on an observation basis that had already gone stale (basis ages of 15 and ~30+ ticks), showing the paused clock's per-turn latency accounting still let action state drift ahead of the controller's model of it.

### median survival: misc/econ-probe-s5-luna-high/econ_probe_s5-luna-high/luna_E133B50_paused/s201_a1 (outcome win, survival 1.0)

The controller established a clean lane split at t=1277 with Agent 0 running Thermal/Biofilter from Z1 and Agent 1 running Power from Z3/Z4, and both agents held near-full four-slot batches through t=6906 (A0.C9) and t=1944 (A1.C3). Node depletions around t=9468 to t=11971 (xeno and ore at Z1, ore at Z2) forced Agent 0 into smaller partial trips (e.g. t=8156-8743 gather x1), while Agent 1 hit a stale dispatch at t=2836 and repeated in-flight interrupts at t=7865-8759 and t=13041 that cost throughput without causing failures. Despite these frictions the model kept all three buffers well above 30 percent of cap for the entire episode, as shown at t=8942 (T=43.3 P=31.7 B=41.4) and t=14379 (T=37.1 P=40.1 B=38.9), and coasted to the horizon with large advance_ticks calls from t=15311 to t=18000. The episode ended in a clean win at t=18000 with all lanes online and integrity at 100 throughout, per the M milestone line at t=1.

Notable failure (t=[7865, 8759]): Agent 1 received a gather dispatch while a gather was already in flight, twice in a row (INTERRUPT A1 gather dispatched while gather in flight x2) Why: The controller's basis for dispatch was stale relative to the agent's actual in-flight action, wasting turns without threatening the buffers because Power stayed above 30/50 throughout this window per the M line at t=8942

