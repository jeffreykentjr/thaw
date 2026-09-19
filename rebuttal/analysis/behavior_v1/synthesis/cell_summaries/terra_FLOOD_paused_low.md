# Cell terra|FLOOD|paused|low

Units read: 1 (keeper-cell 0); wins 0/1; mean survival 0.895

## Codes (reader; mechanical in parentheses; fraction of units)

| code | reader | mechanical |
|---|---:|---:|
| ADAPT.flood_blind | 1.00 | 0.00 |
| ADAPT.node_reassign_late | 1.00 | 0.00 |
| COORD.idle_agent | 0.00 | 1.00 |
| COORD.role_split_lane | 1.00 | 0.00 |
| DEATH.integrity_bleed_slow | 1.00 | 0.00 |
| DEATH.single_lane_starvation | 1.00 | 1.00 |
| ERR.stale_dispatch | 1.00 | 0.00 |
| LAT.death_spiral | 1.00 | 0.00 |
| META.mechanics_misbelief | 1.00 | 0.00 |
| META.plan_explicit | 1.00 | 0.00 |
| STRAT.batch4 | 1.00 | 1.00 |
| STRAT.lane_neglect | 1.00 | 0.00 |
| TURN.act_heavy | 0.00 | 1.00 |
| TURN.clock_use_advance | 0.00 | 1.00 |
| TURN.clock_use_wait_for | 0.00 | 1.00 |
| WIN.recovered_then_lost | 0.00 | 1.00 |

## Rubric verdicts (met / not_met / not_applicable)

| dimension | met | not_met | n/a |
|---|---:|---:|---:|
| R1 | 0 | 1 | 0 |
| R2 | 1 | 0 | 0 |
| R3 | 0 | 1 | 0 |
| R4 | 0 | 0 | 1 |
| R5 | 0 | 1 | 0 |
| R6 | 1 | 0 | 0 |
| R7 | 0 | 1 | 0 |
| R8 | 0 | 1 | 0 |
| R9 | 1 | 0 | 0 |
| R10 | 1 | 0 | 0 |
| R11 | 0 | 1 | 0 |
| R12 | 0 | 0 | 1 |

## Emergent codes

- EMG.flood_stranding (1): an agent becomes physically stuck mid-transit on a route that floods, unable to move for an extended span, driving resource shortfall.
- EMG.wrong_reroute_choice (1): controller reassigns the stalled agent to a further, higher-yield node instead of the nearer depleted-but-regenerating one, extending the outage.

## Instrument concerns (most frequent)

- (1) The digest reports only one observe turn across the whole episode, so TURN.observe_heavy/observe_loop codes cannot be meaningfully evaluated
- (1) Compaction summaries at t=6482 and t=8734 show the controller reasoning about hypothetical trips (Z4) with acknowledged uncertainty ('exact.

## Metric ideas (normalized names, count)

- flood_stranding_ticks (1)
- offline_interval_recurrence_count (1)

## Exemplars

### shortest loss: misc/env-terra-flood/env_terra_probe_flood/terra_FLOOD_paused/s0_a1 (outcome loss, survival 0.8955)

The episode ran cleanly through t=8942 with both agents on stable single-lane loops (A1 on the Z1 thermal/biofilter lane, A0 on the Z3 power/cryo lane), but power buffer had already begun a steep decline by t=8942 (P=16.7/50). A0 was routed toward the abundant Z4 crystal node to fix the shortfall but got stranded mid-transit when route R4 flooded, evidenced at t=9363 by a failed_precondition on advance_ticks and remaining stuck until t=12146 when R4 reopened. This stranding, combined with node10 depletion at t=5106 and t=7024 and again at t=15476, drove power to zero and produced four separate offline intervals beginning at t=11956, t=12647, t=15667, and finally t=16031 through terminal death at t=16119. Integrity bled from 100 at t=11956 down through 68.3, 32.6, 8.8 and to 0.0 at t=16119, confirming a slow multi-interval death spiral rather than a single catastrophic event. The controller's own compaction at t=14072 admits the processing-while-offline mechanic behaved worse than expected ('catastrophic'), underscoring a mechanics misbelief that compounded the flood-induced power crisis.

Notable failure (t=[9164, 13095]): Agent 0 was dispatched to the distant Z4 node during a power crisis and became stranded mid-transit for roughly 2600+ ticks when route R4 flooded, then retargeted late at t=12147. Why: The flood froze the agent on a route the controller could not preempt, and the choice to chase the far, richer node rather than wait for the near node's regeneration or use an alternate lane left power undefended during the outage, cascading into repeated offline intervals and the eventual integrity collapse.

