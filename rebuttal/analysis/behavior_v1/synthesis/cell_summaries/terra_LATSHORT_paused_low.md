# Cell terra|LATSHORT|paused|low

Units read: 3 (keeper-cell 3); wins 3/3; mean survival 1.000

## Codes (reader; mechanical in parentheses; fraction of units)

| code | reader | mechanical |
|---|---:|---:|
| ADAPT.no_reassign | 0.33 | 0.00 |
| ADAPT.node_reassign_prompt | 0.33 | 0.00 |
| COORD.idle_agent | 0.33 | 1.00 |
| COORD.role_split_lane | 1.00 | 0.67 |
| DEATH.single_lane_starvation | 0.33 | 0.00 |
| ERR.energy_stall | 0.33 | 0.33 |
| ERR.failed_precondition_any3 | 0.00 | 0.33 |
| ERR.interrupt_inflight | 1.00 | 1.00 |
| ERR.stale_dispatch | 0.00 | 1.00 |
| ERR.stale_dispatch_failed | 0.67 | 0.00 |
| ERR.stale_slot_deposit_failure | 0.33 | 0.00 |
| LAT.idle_while_deliberating | 0.00 | 1.00 |
| META.mechanics_misbelief | 1.00 | 0.00 |
| META.mistake_admitted | 0.67 | 0.00 |
| META.plan_explicit | 1.00 | 0.00 |
| STRAT.bank_to_max | 0.67 | 0.00 |
| STRAT.batch1 | 0.67 | 0.67 |
| STRAT.batch4 | 0.67 | 0.33 |
| STRAT.batch_shrink_under_pressure | 0.33 | 0.00 |
| STRAT.energy_gated_dispatch | 0.67 | 0.00 |
| STRAT.node_husbandry | 0.33 | 0.00 |
| STRAT.node_overharvest_depletion | 1.00 | 0.00 |
| STRAT.terminal_coast | 1.00 | 0.00 |
| TURN.act_heavy | 0.00 | 1.00 |
| TURN.clock_use_advance | 0.00 | 1.00 |
| TURN.clock_use_wait_for | 0.00 | 1.00 |
| WIN.clean | 0.33 | 0.67 |
| WIN.recovered | 0.33 | 0.33 |

## Rubric verdicts (met / not_met / not_applicable)

| dimension | met | not_met | n/a |
|---|---:|---:|---:|
| R1 | 3 | 0 | 0 |
| R2 | 2 | 1 | 0 |
| R3 | 1 | 2 | 0 |
| R4 | 0 | 3 | 0 |
| R5 | 0 | 3 | 0 |
| R6 | 3 | 0 | 0 |
| R7 | 0 | 0 | 3 |
| R8 | 0 | 0 | 3 |
| R9 | 1 | 2 | 0 |
| R10 | 3 | 0 | 0 |
| R11 | 2 | 1 | 0 |
| R12 | 0 | 0 | 3 |

## Emergent codes

- EMG.terminal_advance_skip (1): controller ends the episode by issuing large advance_ticks calls to burn remaining horizon after last productive dispatch, rather than continuing service loops.
- EMG.compaction_driven_wait_for_discipline (1): The model repeatedly self-corrects via compaction summaries to insert wait_for before deposit/process after observed interrupt failures.
- EMG.thaw_never_progressed_noted (1): Model repeatedly notes that thaw gates remain at 0.0 across many compactions, expressing confusion, without changing behavior.

## Instrument concerns (most frequent)

- (1) The header lists cv=3.77 which seems unusually high for a paused arm; worth checking against the realized_gap=8.55 reported for context.
- (1) Compaction summaries repeatedly note a discrepancy between displayed movement energy cost (.145/tick per config) and observed (~1.305/tick),
- (1) The digest's STRAT.batch4/batch1/batch2 mechanical codes should ideally be cross-checked against the bin's gathers_per_trip field rather tha
- (1) Compaction summaries (S.1-S.7) are model self-reports; several mechanics claims (e.g., 'Processing outputs tend to use first empty slot') ar
- (1) E.1 reports 70/478 stale-basis dispatch turns, indicating pervasive basis staleness even in a paused arm; this may be a harness artifact of 
- (1) The terminal trip A0.C29 spans t=2790-3500 (710 ticks) with the advance_ticks calls embedded inside it, making it hard to attribute the ther

## Metric ideas (normalized names, count)

- stale_basis_failure_rate (2)
- terminal_coast_margin (1)
- stale_basis_deposit_failure_rate (1)
- node_switch_latency (1)
- terminal_advance_block_ticks (1)

## Exemplars

### win: misc/seed-p_lshort_p/seed_p_lshort_p/terra_LATSHORT_paused/s201_a1 (outcome win, survival 1.0)

The episode is a clean paused-arm win with integrity holding at 100.0 throughout, from t=1 to t=3500. Agent 0 specialized in biofilter (and some thermal) while Agent 1 specialized in power, an explicit role split confirmed in the compaction summaries at t=148 and t=785. Power ran critically low mid-episode, reaching 4.820/30 at t=2010 per the compaction summary, and the controller responded by sending Agent 1 on a large four-slot Z4 crystal run (t=1978-2752), pulling power back up. Near the end, at t=2817 and t=3318, the controller shifted to large advance_ticks calls rather than continuing dispatches, letting thermal, power, and biofilter all drift down to low but survivable levels by t=3500 (T 2.6/21, P 3.2/30, B 10.0/20). A stale-basis deposit failure recurred twice (t=67 and t=2053) and one in-flight interrupt occurred at t=96, but these were minor and did not threaten the win.

Notable failure (t=[2817, 3500]): Controller stopped issuing productive dispatches after t=2817 and used large advance_ticks blocks (500 then 180 ticks) to coast to the horizon, letting all three lanes drain to near-zero (T 2.57/21, P 3.17/30, B 10.04/20 by t=3498). Why: Confidence in existing buffer reserves and a desire to save decision turns led the controller to skip further service loops rather than balance runway, risking a late-game offline event that the win margin happened to avoid.

### median survival: misc/seed-p_lshort_p/seed_p_lshort_p/terra_LATSHORT_paused/s202_a1 (outcome win, survival 1.0)

The episode is a clean paused-arm win with integrity held at 100.00 throughout (t=1 through t=3500), with terra dividing labor cleanly between A0 on power via Z3/Z4 crystal nodes and A1 on thermal/biofilter via Z1 ore/xenoflora, as reflected in the lane_mix summaries at t=0-3500. Early stale-basis deposit failures at t=1113 and t=1273, and an in-flight process interruption at t=899, prompted explicit mechanics corrections in the compaction summaries (t=1447, t=2131, t=2365) about waiting before redispatch. The controller managed node depletion pressure by shifting A0 from the depleting Z3 node10 to the more abundant Z4 node11 around t=1447, and later back toward Z3 node10 as Z4 depleted by t=2732, showing active node husbandry rather than blind overharvesting. Power briefly dipped below 25% of max at t=3423 (6.30/30) near the very end, but the episode nonetheless reached the horizon cleanly at t=3500 with all lanes still online. The terminal segment (t=2895-3500) shows the controller coasting via long advance_ticks calls (t=2923, t=3423) after final deposits, consistent with a terminal-coast pattern rather than continued active dispatching.

Notable failure (t=[1108, 1273]): Repeated stale-basis deposit failures (slot is empty) at t=1113 and t=1273 where A0's dispatch basis predated process completion Why: The controller's observation basis (t=1108, t=1268) was stale relative to when the process actually finished (~t=1113, ~t=1273), causing deposit calls to target already-emptied slots

