# Cell terra|L1|replay_2Hz|low

Units read: 1 (keeper-cell 0); wins 1/1; mean survival 1.000

## Codes (reader; mechanical in parentheses; fraction of units)

| code | reader | mechanical |
|---|---:|---:|
| ADAPT.node_reassign_late | 1.00 | 0.00 |
| COORD.role_split_lane | 1.00 | 0.00 |
| ERR.failed_precondition_any3 | 0.00 | 1.00 |
| ERR.interrupt_inflight | 1.00 | 1.00 |
| ERR.stale_dispatch | 1.00 | 0.00 |
| META.mechanics_misbelief | 1.00 | 0.00 |
| META.mistake_admitted | 1.00 | 0.00 |
| META.plan_explicit | 1.00 | 0.00 |
| STRAT.batch1 | 1.00 | 0.00 |
| STRAT.batch4 | 1.00 | 1.00 |
| STRAT.lane_neglect | 1.00 | 0.00 |
| STRAT.preemptive_refill | 1.00 | 0.00 |
| TURN.get_rules_as_clock | 1.00 | 0.00 |
| TURN.observe_heavy | 1.00 | 1.00 |
| TURN.observe_loop | 1.00 | 1.00 |
| WIN.clean | 0.00 | 1.00 |

## Rubric verdicts (met / not_met / not_applicable)

| dimension | met | not_met | n/a |
|---|---:|---:|---:|
| R1 | 1 | 0 | 0 |
| R2 | 0 | 1 | 0 |
| R3 | 0 | 1 | 0 |
| R4 | 0 | 1 | 0 |
| R5 | 0 | 1 | 0 |
| R6 | 1 | 0 | 0 |
| R7 | 0 | 1 | 0 |
| R8 | 0 | 0 | 1 |
| R9 | 0 | 1 | 0 |
| R10 | 1 | 0 | 0 |
| R11 | 1 | 0 | 0 |
| R12 | 0 | 0 | 1 |

## Emergent codes

- EMG.node_depletion_spiral (1): repeated over-harvesting of a low-regen node drives it near zero, forcing progressively smaller batch sizes on every subsequent trip for the rest of the episode.
- EMG.idle_deferral_near_horizon (1): controller explicitly decides not to send an agent out because remaining horizon is short and buffers are judged sufficient without further supply.

## Instrument concerns (most frequent)

- (1) The T table shows A1.C10 with an extremely long RETARGET chain (20 consecutive Z4 retargets between t=6805 and t=6868), suggesting a possibl
- (1) Get_rules usage spikes sharply from near-zero (1-2 per 1800-tick bin) to 490 and above in the last four bins, indicating the controller shif
- (1) Several compaction summaries (S.1-S.53) repeat near-identical mechanics lessons about on-route processing across dozens of cycles, suggestin

## Metric ideas (normalized names, count)

- node_depletion_batch_decay (1)
- stale_dispatch_failure_rate (1)

## Exemplars

### win: misc/compaction-probe-120k-v1/compaction_probe_120k_v1/terra_L1_replay_f1/s0_a1 (outcome win, survival 1.0)

The controller established a stable two-lane role split early (t=254 plan: Agent 0 thermal, Agent 1 power) and both agents ran near-4-slot batched trips through roughly t=9591, restoring all three buffers to healthy levels by t=9000 (P T=59.3 P=45.0 B=47.5). From t=7047 onward node depletion at Z1 (node 8 xeno depleted to 0.0 at t=7047, node 7 ore at t=7792, node 10 cryo at t=11003) forced both agents into shrinking batch sizes, with Agent 1 reduced to single-unit cryo gathers from t=11382 through t=18000. The controller repeatedly misapplied process/deposit commands while agents were still on-route, causing interrupted actions (t=237, t=6340, t=6346) and stale-basis failed deposits later in the run (t=12898, t=17709). Despite heavy observe/get_rules polling to pass simulated time (longest observe run 87 turns at t=7053-7299; get_rules spiking to 490 in the t=10800-12600 bin), the episode reached the horizon at t=18000 with integrity never dropping below 100 and power still at 15.1/100, a comfortable but declining margin driven by node scarcity near the end (t=17465 plan explicitly deferred further supply given ~710 ticks left).

Notable failure (t=[11003, 18000]): Cryo node 10 at Z3 depleted to 0.0 at t=11003, after which Agent 1's trips collapsed from x4 gathers to x1 gathers per cycle for the remainder of the episode, driving power from 53.0/100 at t=11381 down to 17.4/100 by the terminal segment. Why: The controller repeatedly re-sent Agent 1 to the same near-depleted Z3 node instead of switching decisively to the more abundant Z4 node11, causing a slow power-lane starvation that only the long horizon and low drain rate prevented from becoming a loss.

