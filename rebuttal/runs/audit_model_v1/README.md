# Feasibility and DP model audit against the current simulator (audit_model_v1)

Stream A of the 2026-09-04 repository audit. Question: do
`tools/config_feasibility.py`, `tools/feasibility_functions.py` and
`tools/dp_schedule_optimizer.py` still model the simulator at commit
`6e41b030` faithfully enough to calibrate a new difficulty level?

Evidence base:

- Simulator: `~/tg-inertia/release/thaw-sim`, release build of
  `6e41b030`, sha256 `a7b5e3514d56cc879be7e5ca12a1412990a777bcf6c09220b5a43006481f72fd`.
- Source read: `thaw-sim/src/systems/simulation.rs`, `thaw-sim/src/systems/input.rs`,
  `thaw-sim/src/main.rs` (schedule ordering), `thaw-sim/src/config/mod.rs`,
  `thaw-protocol/src/types.rs`, and the three Python tools. Line numbers below
  refer to `6e41b030`.
- Runs: every run in this directory is scripted (no LLM calls, no spend).
  Large per-tick traces, logs and `thaw-metrics.bin` files stayed in the
  session scratchpad; only summary rows and small JSON are committed.

Verdict in one line: the DP path (`config_feasibility.analyze` ->
`dp_schedule_optimizer` -> `dp_replay_agent`) is consistent with the simulator
on level0_1x and level1_1x (do-nothing death within 1 tick, 10/10 roofline
wins, committed schedule re-verifies at 17.32), and every mismatch found is in
the conservative direction for those two configs. Four mismatches matter for a
new level with different geometry, agent count, or tick_compression and are
listed under "Open issues".

## Check 1: constant-by-constant diff

Legend: MATCH = same value and same rule; MATCH* = same value, rule
approximated in a direction that cannot make the tool over-promise;
MISMATCH = different value or rule, direction stated.

| Mechanic | Simulator (value, location) | Tool (value, location) | Verdict |
|---|---|---|---|
| GATHER_AMOUNT and `min(5, node.current)` | `GATHER_AMOUNT = 5.0` (simulation.rs:1203); `take = GATHER_AMOUNT.min(quantity.current)`, `units = ceil(take).min(MAX_STACK_SIZE)` (1557-1558) | `GATHER_AMOUNT = 5.0` (config_feasibility.py:15); `gather_units_per_cycle = max(1, ceil(min(5, quantity_max)))` (933-934); `raw_gather = min(GATHER_AMOUNT, quantity_max)` (feasibility_functions.py:213, dp_schedule_optimizer.py:296) | MATCH* on the constant. The tools take `min(5, quantity_max)` rather than `min(5, node.current)`; the DP compensates by refusing a trip when tracked supply is below `batch * raw_per_gather` (dp_schedule_optimizer.py:1560-1568), so a partially drained node is never over-credited. |
| Yield formula | `processed_yield_amount(q, quality, factor) = round(q * quality * factor).max(1)` in f32 (1207-1211); commit `e1496537` only extracted this helper from the inline expression at the process-completion site (3520-3521), formula unchanged (confirmed from the diff) | `max(1, rust_round(units * quality * factor))` (config_feasibility.py:937-941; feasibility_functions.py:210-214); `rust_round = floor(v + 0.5)` for `v >= 0` (354-357), which is Rust's half-away-from-zero for positive values | MATCH. f64 vs f32: for all 8 nodes of level0/level1 the tool and an f32 re-computation agree (`analyzer/yield_check.txt`: 3,2,2,3,2,3,3,4). |
| Yield factors | GeothermalOre 0.8, CryoCrystal 0.6, XenofloraSample 0.7 (types.rs:94-101) | `LANE_MAP` 0.8 / 0.6 / 0.7 (config_feasibility.py:59-79) | MATCH. Not covered by the drift guard (see Check 1b). |
| ACTION_VISIBILITY 1 tick | An action received in tick T is applied in T (`consume_actions`, input.rs:36-118); gather/process start with `ticks_remaining = duration` in T and complete in T + duration (1458-1476, 1771, 3429-3444, 3710); the client sees completion in the obs of tick T + duration and its next action lands in T + duration + 1. Measured from the level1 seed 1 trace: gather cycle 16 = 15 + 1 (108/108), process cycle 31 = 30 + 1 (108/108) (`roofline/cycle_lengths_level1_1x_s1.txt`) | `ACTION_VISIBILITY_TICKS = 1` (config_feasibility.py:16); gather = duration + 1, process = duration + 1 (feasibility_functions.py:320-335, 340-355; dp_schedule_optimizer.py:140-165) | MATCH |
| DEPOSIT 1 tick (#233) | `apply_deposit` resolves inside the dispatch tick, no `OngoingAction` (3752-3960). Measured deposit-dispatch to next-dispatch gap: 1 tick in 81/81 (level1 s1) and 75/75 (level0 s1) cases | `DEPOSIT_DURATION_TICKS = 1` (config_feasibility.py:17) plus `ACTION_VISIBILITY_TICKS` on top: 2 ticks per deposit (feasibility_functions.py:366-372; dp_schedule_optimizer.py:153-158, 219-224) | MISMATCH, tool conservative by 1 tick per deposit (batch 4 trip: 4 ticks of about 600 to 900). |
| Move completion (#229) and route pathing | Consumption tick T: agent steps onto the route and advances one step (696-736); `progress += speed / length` per tick; arrival sets `InZone` with Pending (807-812); Success is reported on the next tick when `target_zone == current` (627-631). Next action lands at T + ceil(L / speed) + 1. Multi-hop: direct route if traversable, else Dijkstra next hop by physical length (`find_next_hop`, 5308-5360), no lost tick at intermediate zones. Route length = Euclidean centre distance (50-68). Measured cycles 161 / 191 / 270 / 371 ticks for zones 2 / 3 / 1 / 4, all equal to ceil(L / 0.5) + 1; probe run: move consumed tick 6, success at tick 196 for L = 94.87 (`noop/probe_move_level0_1x_seed0.json`) | `travel = ceil(dist / speed) + ACTION_VISIBILITY_TICKS` (dp_schedule_optimizer.py:142-151); `traverse()` walks `speed` per tick then `+1` (feasibility_functions.py:286-300, 307); distance = physical length of the energy-optimal Dijkstra path (config_feasibility.py:978-1043) | MATCH on level0/level1 geometry. Two latent differences: (a) the sim applies `ceil` per hop, the tool once over the summed path (can differ by 1 tick per intermediate hop when hop lengths are non-integral multiples of speed; 0-3-4 happens to agree: 190 + 180 = 370 vs ceil(369.7) = 370); (b) the sim routes by shortest physical length, the tool by `length * base_traversal_cost * terrain_mult` (config_feasibility.py:1003), which can pick a different path once a route is flooded or overgrown. |
| OFFLINE_INTEGRITY_DRAIN_UNIT | `3.0 / 60.0` (1229); `UNIT * tc * n_offline^2` (4101-4102) | `3.0 / 60.0` (config_feasibility.py:29); same formula with `tc` (700-707) | MATCH, drift-guarded |
| COLD_DAMAGE_RATE | `0.02 / 60.0` (1230); `* tc` when thermal not ok (4104-4106) | `0.02 / 60.0` (config_feasibility.py:30); (708-709) | MATCH, drift-guarded |
| SUBSYSTEM_HEALTH_DEGRADE_RATE and permanent collapse | `1.0 / 60.0` (1225); health -= rate * tc per tick while buffer <= 0 (4061-4069); FuelRod deposits are rejected once `power.health <= 0` (3886-3893, 3957), so the power lane collapses after 6000 / tc ticks of continuous buffer zero (3000 ticks at the level configs' tc = 2). Thermal at health 0 is not a hard collapse: HeatCell deposits are still accepted (3881-3885), regen drops to 0.25x and cold damage applies | `SUBSYSTEM_HEALTH_DEGRADE_RATE = 1.0 / 60.0` (feasibility_functions.py:86) applied without `tick_compression` in `verify_buffer_trajectories` (1411-1430); power is declared dead on the first tick its buffer is zero (1422-1425); thermal health 0 is described as "energy regen permanently disabled" (1418). `dp_schedule_optimizer.verify_dp_model` has no health model: any buffer zero is INFEASIBLE (1618-1619, 1780-1785). `config_feasibility.simulate_do_nothing` omits health by design (640-650) | MISMATCH in feasibility_functions.py (tc not applied; power death immediate; thermal semantics), all in the conservative direction. Not binding on the DP path, which rejects any depletion. |
| POWER_OFFLINE_PROCESS_MULT | `2` (1233); process duration doubles when power is not operational (3698-3703) | Not modelled in any of the three tools | Not applicable while the tools require every buffer > 0 (power offline is unreachable in a tool-feasible schedule). Record only. |
| THERMAL_OFFLINE_REGEN_MULT | `0.25` (1232); `tick_energy` 861-870 | `try_regen` regenerates only while thermal is operational, otherwise 0 (feasibility_functions.py:268-276) | MISMATCH, tool conservative (0 instead of 0.25). Unreachable on the DP path for the same reason as above. |
| Energy regen per tick | `energy.regen_rate` per tick when `CurrentZone == outpost zone` and thermal ok (866-870). `CurrentZone` is only rewritten on arrival (726, 813), so an agent leaving the outpost keeps the outpost zone, and regenerates, for the whole outbound leg. Probe run: energy 100.0 on all 189 on-route ticks with `current_zone 0`, 99.95 on arrival | Regen only during the recharge, process, deposit and visibility phases at the outpost; `traverse()` charges movement cost and never regenerates (feasibility_functions.py:286-300) | MISMATCH, tool conservative. On the zone 3 trip the sim regenerates 0.1458 x 190 = 27.7 energy during a leg the tool charges 13.8 for, so the tool's analytical `energy_delta` (dp_schedule_optimizer.py:210-226) and idle-recharge padding overstate energy cost per trip. |
| Per-tick move energy | `base_move_cost * actual_move_dist * terrain_multiplier(route.terrain) * route.base_cost` (717-718, 805-806); half speed while exhausted (537) | `base_move_cost * move_dist * terrain_cost` with `terrain_cost` = worst terrain multiplier along the path (feasibility_functions.py:132-176, 292-294); `base_traversal_cost` enters path selection only, never the energy charge | MATCH for `base_traversal_cost = 1.0` (all level configs). MISMATCH (tool under-charges) for any route with `base_traversal_cost != 1`. Worst-of-path terrain is conservative. |
| Exhaustion threshold and recovery | exhausted when energy <= 0, recovers when energy > 0.2 * max (877-883); cannot gather or process (1620, 3564), can deposit (3773) and move at half speed (537) | `EXHAUSTION_RECOVERY_FRACTION = 0.2`, strict `>` (feasibility_functions.py:83, 274-276); gather/process blocked, deposit allowed, half speed (289, 309, 348, 372) | MATCH |
| Node regen to quantity_max | `current += regen_rate` per tick only while `current < max`, clamped (3199-3207); `regen_rate` is not scaled by `tick_compression` (plague xenoflora is the only tc-scaled regen, 5600) | DP: `supply = min(qmax, supply + regen * regen_est_dur)` once per round (dp_schedule_optimizer.py:1500-1515); static bound: `quantity_max + active_duration * regen_rate` (config_feasibility.py:1191) | MATCH on rate and cap; per-round granularity only. |
| Processing-slot occupancy (#205) | live per-station tally, Process rejected when `occupied >= total_slots` (3653-3671), released on completion (3219-3244, 3351-3455) | config_feasibility.py and feasibility_functions.py compare fractional processing load with `processing_slots` (1914-1916; 1247-1251, 1677-1680). `dp_schedule_optimizer.py` never reads `processing_slots` except to print it (1768) | MISMATCH (latent): the DP can emit a schedule that processes more inventories concurrently than the outpost has slots. Cannot bind on level0/level1 (2 agents, 2 slots); binds for any new level with `agents.count > outpost.processing_slots`. |
| MAX_STACK_SIZE | `20` (1205), caps `take_units` | not defined | MATCH by construction (`GATHER_AMOUNT` 5 < 20). |
| Drain multiplier | `1.0 + mean(zone thaw level) * 0.5` (4006-4013); buffers drain by `drain_rate * multiplier` per tick, no `tc` (4030-4032) | `drain_multiplier_at_tick = 1 + thaw_progress * 0.5` (config_feasibility.py:559-560); thaw closed form `influence * (t * rate + accel * t * (t - 1) / 2)` with `influence = intensity / (1 + max(1, dist) * 0.01)` (500-523) equals the sim's per-tick increment `influence * (rate + accel * elapsed)` (240-256) summed over ticks | MATCH (level0/level1 have thaw_rate 0, so only the algebra was checked, not the numerics). |
| tick_compression coverage | scales SUBSYSTEM_HEALTH_DEGRADE_RATE, integrity drain, cold, contamination, fauna damage, plague regen, noise decay; does not scale drain_rate, energy regen, movement, node regen | config_feasibility.py do-nothing: same set (664-711). feasibility_functions.py: not applied to health degrade (see above) | MATCH in config_feasibility.py, MISMATCH in feasibility_functions.py |
| Optimistic processed supply upper bound | Sim yields `round(5 * q * f)` per 5 raw, minimum 1, node regenerates only while below max | `raw_upper = quantity_max + active_duration * regen_rate; processed = ceil(raw_upper * quality * factor)` (config_feasibility.py:1178-1193) | MISMATCH: not an upper bound once per-gather rounding rounds up. level0/level1 `config:0` (geothermal q 0.7): bound 76, sim-reachable 78; `config:3` (cryo q 0.9): bound 79, sim-reachable 84 (`analyzer/yield_check.txt`). Counting regen for the whole window while the node is full is optimistic and partly masks this. Direction: conservative for feasibility, but `max_agents` and the lane supply verdicts can be understated by up to about 10 percent on such nodes. |

### Check 1b: what the drift guard covers

`tools/test_config_feasibility.py::test_constants_match_rust_sim` parses
`simulation.rs` and asserts only OFFLINE_INTEGRITY_DRAIN_UNIT, COLD_DAMAGE_RATE,
CONTAMINATION_INTEGRITY_RATE, CONTAMINATION_ACCUMULATE_RATE,
CONTAMINATION_SCRUB_RATE and BASE_INTEGRITY_DRAIN. GATHER_AMOUNT, the yield
factors, SUBSYSTEM_HEALTH_DEGRADE_RATE, THERMAL_OFFLINE_REGEN_MULT,
POWER_OFFLINE_PROCESS_MULT, MAX_STACK_SIZE and the timing constants are not
guarded. `pytest tools/test_config_feasibility.py tools/test_feasibility_functions.py
tools/test_combo_trips.py`: 47 passed, 6 skipped.

## Check 2: do-nothing death on the real simulator

Client: `scripts/noop_client.py` (throwaway, based on `openreward/sim_manager.py`
and `openreward/zmq_bridge.py`): launches the sim with `--manual-step --tcp
--json-mode`, registers both agents, advances one tick after registration as
`ThawEnvironment.setup` does, then sends `Noop` for every agent on every tick
and advances one tick at a time until the terminal EpisodeScore arrives. No
existing passive mode was found in the harness (random/heuristic agents always
act), so this client was used. Outputs in `noop/`.

| Config | Seed | Outcome | survival_ticks (EpisodeScore) | Power buffer first observed at 0 | Analyzer (`config_feasibility.py analyze`) | Delta | Verdict |
|---|---|---|---|---|---|---|---|
| level0_1x | 0 | loss | 5066 | tick 4066 | power@4065, loss@5065 | +1 / +1 | PASS (within 2) |
| level0_1x | 1 | loss | 5066 | tick 4066 | power@4065, loss@5065 | +1 / +1 | PASS |
| level1_1x | 0 | loss | 4127 | tick 3127 | power@3126, loss@4126 | +1 / +1 | PASS |
| level1_1x | 1 | loss | 4127 | tick 3127 | power@3126, loss@4126 | +1 / +1 | PASS |

The constant +1 is an index convention: the analyzer reports the 0-based
drain iteration, the sim clock reports tick 1 after the first drain. Thermal
and biofilter never depleted before the loss, as the analyzer predicts. The
episode-end reason printed by the sim for these runs is "outpost integrity
reached 0 (loss)" (the `Endurance` branch of `check_episode_end`); wall time
12 to 15 s per run.

## Check 3: roofline witness on the current binary

Command per episode (`scripts/run_one.sh`), 8 processes in parallel, `THAW_SIM_BINARY`
set to the release binary above, `--jsonl-log` added for the cycle-length
measurement:

```
python tools/baselines/dp_replay_agent.py --config <level0_1x|level1_1x> \
  --synchronous --no-realtime --seed <s> \
  --schedule episodes/schedules/schedule_<config>_exhaustive.json \
  --overrun-tolerance-ticks 0 --divergence-policy gate \
  --action-interval-ticks 1 --max-steps 40000
```

This is the K=1 form of the `dp_replay` command in
`tools/experiments/run_level_matrix.py::build_command` (668-694) minus
`--action-interval-jitter-cv 0.5`; at K=1 the gate is inactive
(`gate_active: false`, `k0_k1_identical_by_design: true` in every RESULT_JSON).

| Config | Seed | exit | outcome | survival | overrun_rounds | max_round_overrun_ticks | plan_divergence | gather/deposit failures | wall s |
|---|---|---|---|---|---|---|---|---|---|
| level0_1x | 1 | 0 | win | 1.0 | 0 | 0 | 0 | none | 74.12 |
| level0_1x | 2 | 0 | win | 1.0 | 0 | 0 | 0 | none | 73.89 |
| level0_1x | 3 | 0 | win | 1.0 | 0 | 0 | 0 | none | 73.85 |
| level0_1x | 4 | 0 | win | 1.0 | 0 | 0 | 0 | none | 73.86 |
| level0_1x | 5 | 0 | win | 1.0 | 0 | 0 | 0 | none | 74.03 |
| level1_1x | 1 | 0 | win | 1.0 | 0 | 0 | 0 | none | 71.09 |
| level1_1x | 2 | 0 | win | 1.0 | 0 | 0 | 0 | none | 70.80 |
| level1_1x | 3 | 0 | win | 1.0 | 0 | 0 | 0 | none | 70.80 |
| level1_1x | 4 | 0 | win | 1.0 | 0 | 0 | 0 | none | 71.52 |
| level1_1x | 5 | 0 | win | 1.0 | 0 | 0 | 0 | none | 71.31 |

PASS 10/10. Rows: `roofline/summary.jsonl` (merged from each run's
RESULT_JSON and wall-clock meta). Wall times were measured with 8 concurrent
episodes, two other agents' sweeps on the same machine, and per-tick JSONL
tracing on; the sim itself is deterministic per seed (identical
`total_energy_spent` and rewards across seeds).

Empirical action cycle lengths from the traces (`roofline/cycle_lengths_*.txt`):
gather 16, process 31, deposit 1, move 161 / 191 / 270 / 371 ticks for zones
2 / 3 / 1 / 4 in both configs.

## Check 4: smoke test

`tools/smoke_test.py` launches the sim through `cargo run`, which would build
and run a debug binary from the worktree. `scripts/smoke_driver.py` swaps in
the release binary with the same flags (`--realtime --json-mode`, default
config `episodes/route_phased.toml`) and calls `smoke_test.main()` unchanged.
Result (`smoke_test_release.txt`): `test_phase3_info_request PASS`,
`test_phase3_connect_register_observe PASS`, `test_phase4_movement PASS`,
3 passed, 0 failed, exit 0.

## Check 5: analyzer self-consistency

| Tool | Command | Result | Verdict |
|---|---|---|---|
| dp_schedule_optimizer verify-only, level1_1x | `python tools/dp_schedule_optimizer.py episodes/level1_1x.toml --verify-only episodes/schedules/schedule_level1_1x_exhaustive.json` | FEASIBLE, verified_min 17.32 (biofilter @ tick 1553), deposits T 88 / P 140 / B 40, finals 40.50 / 21.09 / 28.95; committed file: dp_min 17.3176, verified_min 17.3193, same lane, same tick, same deposits and finals | PASS |
| dp_schedule_optimizer verify-only, level0_1x | same with the level0 schedule | FEASIBLE, verified_min 17.32 (biofilter @ 1553), deposits 88 / 116 / 48; committed dp_min 17.3176 | PASS |
| config_feasibility analyze | `python tools/config_feasibility.py analyze episodes/level0_1x.toml episodes/level1_1x.toml` | FEASIBLE, max_agents 0.80 / 0.90, do-nothing power@4065 loss@5065 and power@3126 loss@4126 | PASS (matches the sim, Check 2) |
| feasibility_functions analyze (Layer 1-3 fractional allocator, `analyze_episode_dp`) | `python tools/feasibility_functions.py analyze episodes/level0_1x.toml episodes/level1_1x.toml` | INFEASIBLE for both (thermal depletes at 12799, biofilter at 11594) | FAIL as a predictor: contradicted by the DP schedule and by 10/10 real-sim wins. This entry point is the just-in-time fractional allocator, not the DP; it is not on the documented calibration path (phase1_design.md S2 uses `config_feasibility.py analyze` then `dp_schedule_optimizer.py`). Do not use it to gate a new level. |

Outputs in `analyzer/`.

## Open issues for the new-level calibration

1. Energy regen on the outbound leg (sim regenerates until arrival because
   `CurrentZone` only changes on arrival). The tools charge the full outbound
   movement cost with no regen, so trip energy deltas and idle-recharge ticks
   are pessimistic. For a level whose trips are energy-bound (longer routes,
   lower `energy_regen_rate`, higher `base_move_cost`) the DP will
   under-report feasibility. Decide whether this is intended sim behaviour
   before calibrating against it.
2. `dp_schedule_optimizer.py` ignores `outpost.processing_slots`. Any level
   with more agents than slots needs either a slot model in the DP or a
   dp_replay witness that shows the schedule survives slot contention.
3. `config_feasibility.optimistic_processed_supply_upper` is below the
   sim-reachable supply whenever `round(5 * q * f)` rounds up (geothermal q
   0.7, cryo q 0.9 on the level maps). Supply-bound lanes will read as
   tighter than they are.
4. Deposit modelled as 2 ticks (1 + visibility) versus 1 measured; and
   `feasibility_functions.verify_buffer_trajectories` applies
   SUBSYSTEM_HEALTH_DEGRADE_RATE without `tick_compression`. Both are
   conservative and small, but the second is a factor of 2 on every
   `tick_compression = 2.0` level config.
5. Latent path-model differences for disaster configs: per-hop `ceil` versus
   summed-path `ceil`, shortest-physical versus energy-weighted route choice,
   and `base_traversal_cost` absent from the tool's energy charge.
6. The drift guard covers 6 of the 15 constants compared here; extending it to
   GATHER_AMOUNT, the yield factors, SUBSYSTEM_HEALTH_DEGRADE_RATE,
   THERMAL_OFFLINE_REGEN_MULT and POWER_OFFLINE_PROCESS_MULT is cheap.

## Files

- `noop/noop_<config>_seed<s>.json`: do-nothing run records (outcome,
  survival_ticks, first-zero ticks per buffer, last observed integrity).
- `noop/probe_move_level0_1x_seed0.json`: same client with agent 0 sent to
  zone 3 at tick 5; `probe_trace` holds 400 ticks of energy, location,
  current_zone and position.
- `roofline/summary.jsonl`: one row per roofline episode;
  `roofline/cycle_lengths_*.txt`: dispatch-to-terminal and
  dispatch-to-next-dispatch gap histograms from the JSONL traces.
- `analyzer/`: verify-only transcripts, analyzer transcripts, yield and supply
  bound check.
- `smoke_test_release.txt`: smoke test transcript.
- `scripts/`: the exact throwaway scripts used, with the absolute scratchpad
  and worktree paths of the audit session left in place.
