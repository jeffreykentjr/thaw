# Cell terra|E200S200|paused|low

Units read: 1 (keeper-cell 0); wins 1/1; mean survival 1.000

## Codes (reader; mechanical in parentheses; fraction of units)

| code | reader | mechanical |
|---|---:|---:|
| ADAPT.no_reassign | 1.00 | 0.00 |
| COORD.role_split_lane | 1.00 | 1.00 |
| DEATH.late_error | 1.00 | 0.00 |
| DEATH.single_lane_starvation | 1.00 | 0.00 |
| ERR.failed_precondition_any3 | 0.00 | 1.00 |
| ERR.stale_dispatch | 1.00 | 1.00 |
| META.mechanics_misbelief | 1.00 | 0.00 |
| META.plan_explicit | 1.00 | 0.00 |
| STRAT.batch4 | 1.00 | 1.00 |
| STRAT.multi_lane_trip | 1.00 | 0.00 |
| STRAT.single_lane_cycling | 1.00 | 0.00 |
| TURN.act_heavy | 0.00 | 1.00 |
| TURN.clock_use_advance | 0.00 | 1.00 |
| TURN.clock_use_wait_for | 1.00 | 1.00 |
| TURN.observe_heavy | 1.00 | 0.00 |
| WIN.recovered | 1.00 | 1.00 |

## Rubric verdicts (met / not_met / not_applicable)

| dimension | met | not_met | n/a |
|---|---:|---:|---:|
| R1 | 1 | 0 | 0 |
| R2 | 1 | 0 | 0 |
| R3 | 0 | 1 | 0 |
| R4 | 0 | 1 | 0 |
| R5 | 0 | 1 | 0 |
| R6 | 1 | 0 | 0 |
| R7 | 1 | 0 | 0 |
| R8 | 0 | 0 | 1 |
| R9 | 1 | 0 | 0 |
| R10 | 1 | 0 | 0 |
| R11 | 0 | 1 | 0 |
| R12 | 0 | 0 | 1 |

## Emergent codes

- EMG.reserve_drawdown_gamble (1): The controller explicitly plans to let a lane run offline temporarily to finish a long-distance gather trip rather than aborting it, judging the integrity cost acceptable.
- EMG.node_switch_by_depletion (1): Agent voluntarily switches gather node/zone lane when the original node's stock declines, without any hard game-forced trigger.

## Instrument concerns (most frequent)

- (1) The step list detail was moved to a sidecar (digest_version=1.1 compressed=X step list moved to sidecar), so per-dispatch STALE flags beyond
- (1) A1.C23 is an ABORTED cycle with no gather at t=16498-18000, truncated by horizon; the digest does not show whether this was a controller dec

## Metric ideas (normalized names, count)

- lane_source_switch_lag (1)
- foreseen_offline_buffer_margin (1)

## Exemplars

### win: misc/econ-probe-terra-e200/econ_probe_terra-e200/terra_E200S200_paused/s0_a1 (outcome win, survival 1.0)

The controller established a clean lane split early, with A0 dedicated to power via CryoCrystal runs at t=2-9430 and A1 covering thermal/biofilter via mixed ore/xenoflora trips at t=3-16497, and this division persisted almost the entire episode. Around t=6363 A0 switched its power-lane source from the depleting Z3 node10 to the more plentiful Z4 node11, a self-initiated adaptation captured in the compaction summary. Power buffer bled down steadily through the last third of the run, reaching 2.56/100 at t=17110 and finally hitting zero, causing an offline interval from t=17497 to t=17618 that pushed integrity down to 70.1 by t=17617. The controller had anticipated this at t=17110, explicitly accepting the temporary offline state as survivable while it finished hauling the last crystal batch, and the recovery closed within 121 ticks, letting the episode reach the horizon at t=18000 as a win with integrity at 70.1. Minor mechanics friction appeared early, with stale-basis deposit failures at t=519 and t=1924 stemming from misjudged in-flight process completion timing.

Notable failure (t=[17110, 17618]): Power buffer was allowed to run to zero (t=17497) while A0 was still returning from the distant Z4 crystal node, causing a 121-tick power offline interval and an integrity drop from 100 to 70.1 Why: The controller's own compaction summary at t=17110 shows this was a deliberate, foreseen tradeoff: it judged the offline interval and integrity cost acceptable rather than restructuring the lane earlier or pulling A1 in to cover, prioritizing finishing the long Z4 haul over closing the power gap sooner

