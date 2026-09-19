# Cell luna|L1|paused|low

Units read: 1 (keeper-cell 0); wins 1/1; mean survival 1.000

## Codes (reader; mechanical in parentheses; fraction of units)

| code | reader | mechanical |
|---|---:|---:|
| ADAPT.node_reassign_late | 1.00 | 0.00 |
| ADAPT.node_reassign_prompt | 1.00 | 0.00 |
| COORD.idle_agent | 0.00 | 1.00 |
| COORD.role_split_lane | 1.00 | 1.00 |
| ERR.energy_stall | 1.00 | 0.00 |
| ERR.stale_dispatch | 1.00 | 0.00 |
| META.mistake_admitted | 1.00 | 0.00 |
| META.plan_explicit | 1.00 | 0.00 |
| STRAT.batch4 | 1.00 | 1.00 |
| STRAT.reactive_refill | 1.00 | 0.00 |
| TURN.act_heavy | 0.00 | 1.00 |
| TURN.clock_use_advance | 0.00 | 1.00 |
| TURN.clock_use_wait_for | 0.00 | 1.00 |
| WIN.clean | 0.00 | 1.00 |

## Rubric verdicts (met / not_met / not_applicable)

| dimension | met | not_met | n/a |
|---|---:|---:|---:|
| R1 | 1 | 0 | 0 |
| R2 | 1 | 0 | 0 |
| R3 | 0 | 1 | 0 |
| R4 | 0 | 0 | 1 |
| R5 | 0 | 1 | 0 |
| R6 | 1 | 0 | 0 |
| R7 | 0 | 0 | 1 |
| R8 | 0 | 0 | 1 |
| R9 | 0 | 1 | 0 |
| R10 | 1 | 0 | 0 |
| R11 | 1 | 0 | 0 |
| R12 | 0 | 0 | 1 |

## Emergent codes

- EMG.deposit_slot_reuse_confusion (1): Repeated failed deposit attempts on an empty slot after processing consumed the slot's contents, indicating a persistent slot-tracking error.

## Instrument concerns (most frequent)

- (1) The M buffer milestone table samples only at ~10% horizon intervals, so the true minimum power buffer between t=11315 and t=16046 may be und
- (1) The digest header reports fail=2 total decision turns but only two failed_precondition E lines are shown (t=710, t=4666), so it is unclear i
- (1) Compaction summaries (S.1-S.8) are verbose narrative restatements; several (S.5, S.6, S.7) show power near-critical language while the M tab

## Metric ideas (normalized names, count)

- power_runway_min_fraction (1)
- stale_dispatch_rate (1)

## Exemplars

### win: misc/compaction-probe-120k-v1/compaction_probe_120k_v1/luna_L1_paused/s0_a1 (outcome win, survival 1.0)

At t=1 both subsystems started near 20-25% of max and by t=8978 power had dropped to 20.2/100, with the summary flagging power as the persistently critical lane while thermal and biofilter climbed steadily through t=16046. Agent 0 ran a stable thermal/biofilter loop out of Zone 1 through t=8562 when node 7 depleted, prompting a later shift to Zone 2 ore by t=14831 (A0.C17). Agent 1 struggled with a longer, more fragile power loop, hitting two stale-dispatch deposit failures at t=710 and t=4666 from targeting an already-emptied slot, and finally aborting a gather entirely at t=17446-18000 without any recorded action. Despite six compactions restating the same lane plan and the power buffer bottoming near 5.4/100 at t=12002, the episode reached the horizon at t=18000 with integrity intact at 100 throughout (per M line at t=18000).

Notable failure (t=[710, 4666]): Agent 1 issued deposit(target=0,slot=1) twice (t=710 and t=4666) against a slot the digest shows as already empty, both flagged STALE against a process action whose basis had already ended. Why: The controller's dispatch basis lagged the true state after processing had already completed and emptied the slot, producing a failed_precondition on a stale read rather than a fresh observation.

