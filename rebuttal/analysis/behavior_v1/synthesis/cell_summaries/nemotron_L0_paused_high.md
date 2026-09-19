# Cell nemotron|L0|paused|high

Units read: 1 (keeper-cell 0); wins 0/1; mean survival 0.984

## Codes (reader; mechanical in parentheses; fraction of units)

| code | reader | mechanical |
|---|---:|---:|
| COORD.idle_agent | 1.00 | 1.00 |
| COORD.symmetric | 1.00 | 1.00 |
| DEATH.integrity_bleed_slow | 1.00 | 0.00 |
| DEATH.late_error | 1.00 | 0.00 |
| DEATH.multi_lane_collapse | 1.00 | 0.00 |
| DEATH.single_lane_starvation | 0.00 | 1.00 |
| ERR.failed_precondition_any3 | 0.00 | 1.00 |
| ERR.failed_precondition_loop | 1.00 | 0.00 |
| ERR.interrupt_inflight | 1.00 | 0.00 |
| ERR.stale_dispatch | 1.00 | 0.00 |
| LAT.death_spiral | 1.00 | 0.00 |
| META.summary_unavailable | 1.00 | 1.00 |
| STRAT.batch1 | 1.00 | 1.00 |
| STRAT.lane_neglect | 1.00 | 0.00 |
| TURN.act_heavy | 0.00 | 1.00 |
| TURN.clock_use_advance | 0.00 | 1.00 |
| TURN.clock_use_wait_for | 0.00 | 1.00 |
| WIN.recovered_then_lost | 0.00 | 1.00 |

## Rubric verdicts (met / not_met / not_applicable)

| dimension | met | not_met | n/a |
|---|---:|---:|---:|
| R1 | 0 | 1 | 0 |
| R2 | 0 | 1 | 0 |
| R3 | 0 | 1 | 0 |
| R4 | 1 | 0 | 0 |
| R5 | 0 | 1 | 0 |
| R6 | 0 | 1 | 0 |
| R7 | 0 | 1 | 0 |
| R8 | 0 | 0 | 1 |
| R9 | 0 | 1 | 0 |
| R10 | 0 | 1 | 0 |
| R11 | 0 | 1 | 0 |
| R12 | 0 | 0 | 1 |

## Emergent codes

- EMG.route_length_mismatch_processing (1): controller repeatedly attempts process while agent is still at a remote zone whose route length exceeds the process input-range check, generating repeated identical failures across many cycles.

## Instrument concerns (most frequent)

- (1) All 7 compaction summaries are marked unavailable (t=1852,4321,6516,9318,11265,13992,16503), removing any META.plan_explicit or META.mistake
- (1) Multiple provider_response truncated_output_retry events (t=4321,9318,14198,14582,16503,17637,17638) cluster near compactions and the termin
- (1) The repeated 'out of range: 94.9 > 10.0' failed_precondition pattern recurs at nearly identical wording across many ticks, suggesting either

## Metric ideas (normalized names, count)

- failed_precondition_rate_by_zone (1)
- lane_imbalance_index (1)

## Exemplars

### shortest loss: misc/converse-probe-nem-highv2/converse_probe_nem-highv2/nemotron_L0_paused/s0_a1 (outcome loss, survival 0.9841111111111112)

Early play was orderly, with both agents cycling lanes and depositing steadily through t=1 to t=8890, keeping all buffers above 50% of their milestone targets by t=8890. From t=8890 onward power and biofilter began a slow decline while thermal was occasionally overserved (t=10708 T=28.8), showing lane imbalance building. A recurring failed_precondition mechanic ("out of range" errors) recurred across many cycles from t=5398 through t=16730, wasting turns without changing state. Power went offline at t=16402 and briefly recovered by t=16522, but then both power (t=17516) and biofilter (t=17494) went offline simultaneously, and an in-flight move was interrupted at t=17636 ("INTERRUPT A0 move_to retargeted while moving"), preventing recovery before integrity collapsed to zero at t=17714.

Notable failure (t=[17494, 17714]): Biofilter went offline at t=17494 and never recovered; power also dropped offline again at t=17516, producing a two-lane collapse in the terminal segment before integrity hit zero at t=17714. Why: Both agents were caught in transit at the critical moment (A0 moving to zone 1, A1 moving toward zone 3) rather than pre-positioned with biofilter goods, and a retarget interrupted A0's in-flight move at t=17636, delaying any possible last-second deposit.

