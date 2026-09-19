# Cell terra|L0|replay_16Hz|low

Units read: 1 (keeper-cell 1); wins 0/1; mean survival 0.394

## Codes (reader; mechanical in parentheses; fraction of units)

| code | reader | mechanical |
|---|---:|---:|
| COORD.idle_agent | 1.00 | 1.00 |
| COORD.role_split_lane | 1.00 | 1.00 |
| DEATH.integrity_bleed_slow | 1.00 | 0.00 |
| DEATH.late_error | 1.00 | 0.00 |
| DEATH.single_lane_starvation | 1.00 | 1.00 |
| ERR.failed_precondition_any3 | 0.00 | 1.00 |
| ERR.slot_misread | 1.00 | 0.00 |
| ERR.stale_dispatch | 1.00 | 1.00 |
| LAT.command_starvation | 1.00 | 0.00 |
| LAT.death_spiral | 1.00 | 0.00 |
| LAT.idle_while_deliberating | 1.00 | 1.00 |
| STRAT.batch1 | 1.00 | 1.00 |
| STRAT.multi_lane_trip | 1.00 | 0.00 |
| STRAT.reactive_refill | 1.00 | 0.00 |
| STRAT.single_lane_cycling | 1.00 | 0.00 |
| TURN.act_heavy | 1.00 | 1.00 |
| WIN.recovered_then_lost | 0.00 | 1.00 |

## Rubric verdicts (met / not_met / not_applicable)

| dimension | met | not_met | n/a |
|---|---:|---:|---:|
| R1 | 0 | 1 | 0 |
| R2 | 0 | 1 | 0 |
| R3 | 0 | 1 | 0 |
| R4 | 1 | 0 | 0 |
| R5 | 0 | 1 | 0 |
| R6 | 1 | 0 | 0 |
| R7 | 0 | 1 | 0 |
| R8 | 0 | 0 | 1 |
| R9 | 0 | 1 | 0 |
| R10 | 0 | 0 | 1 |
| R11 | 0 | 1 | 0 |
| R12 | 0 | 0 | 1 |

## Emergent codes

- EMG.gap_bound_serial_micromanage (1): The controller issues one primitive action per turn per agent and never queues, so each ~25-tick realized gap buys at most one step, making an entire gather-process-deposit cycle span hundreds of ticks.
- EMG.batch_collapse_under_pressure (1): After the first full 4-slot trip, later trips gather only 1 slot even though the lanes were more critical, cutting yield per dispatch exactly when supply was needed most.
- EMG.terminal_restart_of_full_loop (1): With power already at 0 and integrity falling, both agents are sent out on fresh multi-leg gather trips that cannot return before integrity reaches zero.

## Instrument concerns (most frequent)

- (1) Realized gap 24.60 with p50=23 ticks per turn against a ~50-tick loop means the harness clock alone forces most of the observed 80 percent i
- (1) 31 of 46 dispatches carry a STALE flag with basis age p50=48 ticks, so the controller was systematically acting on observations older than o
- (1) config is level0_6x_fast with horizon 3000, not the 18000-tick L0 in the rubric table, so R12/R1 thresholds calibrated on the standard L0 sc
- (1) E.15 terminal_state is logged at t=1186 while integrity floor is at t=1182; a small off-by-step in terminal accounting.

## Metric ideas (normalized names, count)

- slots_per_trip_trend (1)
- terminal_loop_feasibility (1)
- gap_cost_per_deposit (1)
- stale_failure_rate (1)

## Exemplars

### shortest loss: misc/seed-laf/seed_laf/terra_L0_replay_f4/s201_a1 (outcome loss, survival 0.394)

The controller played act-heavy and cleanly role-split from the start (t=0-1182 'lane_mix={'power': 6}' for A1 versus thermal/biofilter for A0), spending only 2 observes out of 48 decision turns, but every turn cost about 25 simulated ticks (t=0 'latency_advanced_ticks p50=23 p90=31 max=35 over 48 turns'), so each agent completed only three cycles in 1182 ticks and sat idle roughly 80 percent of the time (t=0-1182 'idle=944t (79.9% of survival'). The first trips were full-slot (t=59-647 'gather x4 node7x3 node8 ore/xeno 15u'), but both agents' later trips collapsed to a single slot (t=648-1091 'gather x1 node8 xeno 5u'), so deposit throughput fell below the power drain and power crossed 10 percent by t=398. Power hit zero and went offline at t=806, was briefly recovered at t=827 ('power back ONLINE (offline since t=806)'), then relapsed at t=1092 and never recovered, bleeding integrity from 100 at t=806 to 0 at t=1182. Two-thirds of dispatches were made on stale bases (t=0 'STALE-basis dispatches: 31/46 dispatch turns'), including three failed preconditions from slot/state misreads at t=337, t=487 and t=805 that each wasted a full ~25-tick gap. The terminal choice was to restart whole gather loops with power already at zero (t=1058 move to Z3, t=1091 move to Z1), which could not deliver goods before integrity ran out at t=1182.

Notable failure (t=[1058, 1182]): With power at 0.84 then 0.00 and integrity already down to 61, both agents were dispatched on fresh outbound gather trips (t=1058 A1 move_to zone 3, t=1091 A0 move_to zone 1, then single-node gathers at t=1116 and t=1139) instead of processing or depositing anything still in inventory. Why: At a realized gap of ~25 ticks per turn, a full move-gather-return-process-deposit chain costs several hundred ticks, far longer than the ~90 ticks of integrity left after t=1092, so the terminal plan was arithmetically unable to close the offline interval.

