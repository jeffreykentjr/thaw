# Cell terra|LATSHORT|replay_4Hz|low

Units read: 3 (keeper-cell 3); wins 3/3; mean survival 1.000

## Codes (reader; mechanical in parentheses; fraction of units)

| code | reader | mechanical |
|---|---:|---:|
| ADAPT.node_reassign_prompt | 0.33 | 0.00 |
| COORD.idle_agent | 0.00 | 1.00 |
| COORD.role_split_lane | 1.00 | 1.00 |
| ERR.failed_precondition_any3 | 0.00 | 0.67 |
| ERR.failed_precondition_loop | 0.33 | 0.00 |
| ERR.interrupt_inflight | 0.33 | 0.33 |
| ERR.slot_misread | 0.33 | 0.00 |
| ERR.stale_dispatch | 0.00 | 1.00 |
| ERR.stale_dispatch_failed | 1.00 | 0.00 |
| LAT.idle_while_deliberating | 0.00 | 1.00 |
| META.mechanics_misbelief | 0.67 | 0.00 |
| META.mistake_admitted | 0.67 | 0.00 |
| META.plan_explicit | 1.00 | 0.00 |
| STRAT.batch2 | 0.00 | 0.33 |
| STRAT.batch4 | 1.00 | 0.67 |
| STRAT.batch_shrink_under_pressure | 0.33 | 0.00 |
| STRAT.node_overharvest_depletion | 1.00 | 0.00 |
| STRAT.reactive_refill | 0.33 | 0.00 |
| STRAT.single_lane_cycling | 0.33 | 0.00 |
| STRAT.terminal_coast | 1.00 | 0.00 |
| TURN.observe_heavy | 0.33 | 0.00 |
| TURN.observe_loop | 0.33 | 1.00 |
| TURN.transit_polling | 0.33 | 0.00 |
| WIN.clean | 0.67 | 1.00 |

## Rubric verdicts (met / not_met / not_applicable)

| dimension | met | not_met | n/a |
|---|---:|---:|---:|
| R1 | 3 | 0 | 0 |
| R2 | 2 | 1 | 0 |
| R3 | 1 | 2 | 0 |
| R4 | 0 | 2 | 1 |
| R5 | 0 | 3 | 0 |
| R6 | 3 | 0 | 0 |
| R7 | 0 | 3 | 0 |
| R8 | 0 | 0 | 3 |
| R9 | 1 | 2 | 0 |
| R10 | 3 | 0 | 0 |
| R11 | 3 | 0 | 0 |
| R12 | 0 | 0 | 3 |

## Emergent codes

- EMG.carried_goods_capacity_loss (1): an agent carries already-processed goods on outbound/return trips, reducing available raw-gather slot capacity, as self-noted by the model across multiple compactions.
- EMG.high_idle_share_despite_win (1): both agents post idle fractions above two-thirds of the survival horizon while still winning cleanly

## Instrument concerns (most frequent)

- (1) digest_version=1.1 notes 'compressed=X step list moved to sidecar', so per-dispatch STALE flag details beyond the aggregate in E.2 are not f
- (1) The terminal segment shows repeated observe() calls advancing variable ticks (+3 to +8), consistent with realized_gap=9.19 but not independe
- (1) The digest reports realized_gap=9.76 with STALE dispatches at 189/353 (54%), suggesting the STALE flag may be triggered routinely by normal 
- (1) Compaction summaries (S.1-S.5) are lengthy free-text plans; several report numeric buffer estimates that are approximations ('approximately'
- (1) The T-table line for A1.C13 shows 'deposit x1 ?' with an unresolved target, suggesting a digest rendering gap rather than a model behavior.
- (1) High STALE dispatch rate (169/327) appears to be a structural artifact of the replay clock advancing time per turn rather than a controller-

## Metric ideas (normalized names, count)

- stale_basis_failure_rate (1)
- terminal_safety_margin_ticks (1)
- stale_dispatch_rate (1)
- carried_goods_capacity_penalty (1)
- stale_dispatch_failure_rate (1)
- near_node_depletion_recovery_lag (1)

## Exemplars

### win: misc/seed-p_lshort_r4/seed_p_lshort_r4/terra_LATSHORT_replay_f1/s201_a1 (outcome win, survival 1.0)

The episode opens with terra establishing a clean role split at t=22 with Agent 0 running the power lane via Z0↔Z3 and Agent 1 the thermal/bio lane via Z0↔Z1, sustaining full four-slot batches through t=2160. The Z3 crystal node is overharvested and hits near-zero at t=2025, prompting Agent 0 to shift to the Z4 node from around t=1008 onward, an adaptation the model narrates explicitly in the compaction at t=1471 ('It went to Z4 for abundant crystal after Z3 became depleted'). Stale-basis dispatch failures recur at t=780 and t=1536 when deposits target slots the model believed still held processed goods, showing latency-induced state mismatch rather than a mechanics misunderstanding. In the final stretch the controller declares safety at t=3410 ('do not send agents out; just use Observe to advance time until victory') and executes a long observe-only tail from t=3374 to t=3499, reaching the horizon at t=3500 with integrity intact at 100 throughout the episode (t=12 through t=3500).

Notable failure (t=[780, 1536]): Two deposit calls (t=780, t=1536) failed with 'slot is empty' because the dispatch basis predated the completion of an in-flight process action. Why: Under the replay clock, observation basis ages (p50=14, max=193 per E.2) meant the controller issued deposits against stale inventory snapshots, a latency artifact rather than a planning error, and both failures were absorbed without cascading.

### median survival: misc/seed-p_lshort_r4/seed_p_lshort_r4/terra_LATSHORT_replay_f1/s202_a1 (outcome win, survival 1.0)

The episode reached the t=3500 horizon as a clean win with integrity holding at 100 throughout (t=8 integrity floor 100.00; t=3500 horizon reached (win)), while both agents maintained strict role separation, Agent 0 on power (t=0-3500 lane_mix={'power': 50}) and Agent 1 on thermal/biofilter (t=0-3500 lane_mix={'thermal': 27, 'biofilter': 19}). Power and thermal both dipped below 25% of max late in the episode (t=3271 thermal first < 25% of max, t=2644 power first < 25% of max), and the model tracked the node depletion at Z3 by relocating Agent 0 to the more abundant Z4 node at t=1354 ("Z3 Cryo node 10 became low (~17.6), so I moved Agent 0's operating lane to Z4 Cryo node 11"). Stale-basis dispatches were pervasive (t=0 E.2 STALE-basis dispatches: 189/353 dispatch turns) and produced repeated failed deposits/gathers into already-emptied or already-filled slots (t=878, t=1147, t=3172, t=3375), plus one direct interrupt of an in-flight process (t=1509 INTERRUPT A1 process dispatched while process in flight). Observe usage rose sharply near the end (t=3150-3500 dispatch=25 observe=24), consistent with the controller settling into a low-risk terminal posture as buffers stayed comfortably positive through t=3500.

Notable failure (t=[1509, 1509]): A1's process dispatch interrupted its own in-flight process (t=1509 A1 process(input_slot=1,station=0) -> interrupted [target changed]; t=1509 INTERRUPT A1 process dispatched while process in flight (est end t=1510)) Why: The controller issued a redundant blocking process command one tick before the previous process would have completed, wasting the near-finished action and requiring a redo, consistent with the model's own noted lesson about not redispatching just at completion (t=1996 'Never redispatch a blocking process exactly at completion without confirmation').

