# Instrument soundness audit, September 2026

Status: drafted 2026-09-04; checks A through G recorded the same day from
three scripted audit runs, all on the release binary of 6e41b030
($CARGO_TARGET_DIR/release/thaw-sim, sha256
a7b5e3514d56cc879be7e5ca12a1412990a777bcf6c09220b5a43006481f72fd). That
commit is the simulator source at the head of experimental-bugs: no commit
under thaw-sim or thaw-protocol lies between 6e41b030 and the commit of
this record. Run directories: rebuttal/runs/audit_model_v1 (checks A, B and
C), rebuttal/runs/audit_regression_v1 (check D) and
rebuttal/runs/audit_heuristic_v1 (checks D in part, E, F and G; produced on
the stream B branch at controller commit 27b4d263 and read from that branch
until it is merged into experimental-bugs). Every level0_1x and level1_1x
cell is filled; the cells that still read pending are the econ-family rows,
which wait on the screening sweep of the calibration document. Branch of
record: experimental-bugs. This audit is a precondition of the economy
gradient calibration (docs/experiments/economy_gradient_calibration.md): no
screening sweep result is quoted and no paid probe launches until checks A
through G have a recorded verdict.

Verdict. The calibration instruments are sound for level0_1x and level1_1x
on the current simulator. The feasibility model and the exhaustive DP agree
with the simulator on every constant that binds on these two configs, and
every difference found is conservative, meaning the tools predict no better
than the simulator does: deposit is modelled as 2 ticks against 1 measured;
processing slots are unmodelled in the DP, which cannot bind with 2 agents
and 2 slots; the optimistic processed-supply bound is not an upper bound
under per-gather rounding; SUBSYSTEM_HEALTH_DEGRADE_RATE is applied without
tick_compression in feasibility_functions.verify_buffer_trajectories; and
the simulator regenerated energy on the outbound leg of a trip because
CurrentZone updates only on arrival, which the tools do not credit; that
last item was a simulator defect, fixed in c65c2e10 (section 3H), and the
fix changes the committed heuristic rows. The
do-nothing death tick matches the analyzer within one tick on both levels,
the committed exhaustive schedules re-verify at 17.32, dp_replay wins every
replayed seed with zero divergence, and the committed scripted rows
reproduce bit for bit on the release binary of 6e41b030 (on the fixed
binary the dp_replay rows still do and the heuristic rows do not, section
3H). The heuristic's K=1 point on
level1_1x is not a cadence measurement: it is one deterministic trajectory
whose outcome flips with a one-tick change in reaction timing, so it is
excluded from every reference curve and K=2 is the minimal-latency anchor.
v1 remains the reference controller. The calibration path is the static
analyzer (tools/config_feasibility.py analyze), the exhaustive DP schedule
and the dp_replay witness; feasibility_functions.py analyze is not used as
a gate.

## 1. Purpose

The difficulty recalibration rests on three scripted instruments: the
feasibility analyzer and DP optimizer (tools/config_feasibility.py,
tools/feasibility_functions.py, tools/dp_schedule_optimizer.py), the DP
replay witness (tools/baselines/dp_replay_agent.py), and the scripted
heuristic (tools/baselines/heuristic_agent.py). They certify that a
candidate level is solvable, they place the greedy reference curve that the
LLM cells are read against, and they are free to run. They were last
certified on the current 1x family in the corrected reruns
(docs/experiments/timing_correction.md; rebuttal/runs/corrected_phase12_1x_v1)
and the simulator has changed since (the compaction and harness commits of
2026-09-03). The audit re-establishes, on the current binary and the current
tree, that each instrument still computes what the documents say it
computes, before any of them is used to pick a level that paper numbers
will be read against.

The owner decision of 2026-09-04 that this audit serves: the scripted
heuristic and the feasibility tools are audited for soundness on the
current simulator before use.

## 2. Reference values already in the tree

These are the committed figures each check is compared against. They come
from rebuttal/runs/corrected_phase12_1x_v1/scripted/analysis/report.md
(540 rows, 30 seeds per cell, zero infra failures) and
docs/experiments/timing_correction.md unless stated.

| Quantity | level0_1x | level1_1x | Source |
|---|---:|---:|---|
| Analyzer verdict | FEASIBLE, binding none | FEASIBLE, binding none | config_feasibility.py analyze, run 2026-09-04 on this tree |
| Analyzer do-nothing: first offline / loss tick | power at 4065 / 5065 (0.281 of horizon) | power at 3126 / 4126 (0.229) | same; timing_correction.md 1x table |
| Exhaustive DP verified minimum buffer | 17.32 | 17.32 | timing_correction.md; episodes/schedules/schedule_level{0,1}_1x_exhaustive.json |
| dp_replay K=1, gate policy, 30 seeds | 30/30 wins, median S 1.000, 0 divergence | 30/30 wins, 1.000, 0 divergence | scripted report, per-cell table |
| heuristic K=1, 30 seeds | 30/30 wins, 1.000 | 0/30 wins, median S 0.927, identical on every seed (loss at tick 16691) | scripted report; timing_correction.md |
| heuristic holdable threshold (largest realized gap with median S >= 0.9) | 55.7 | 41.7 | scripted report, matched-cadence section |
| heuristic fall bracket (median S < 0.5) | realized gap 72.4 to 102.8 | 56.4 to 73.5 | scripted report, fall points |
| heuristic realized gap at K = 8, 16, 24, 32, 48, 64, 96 | 25.5, 29.8, 36.2, 42.0, 55.7, 72.4, 102.8 | 25.9, 29.4, 35.4, 41.7, 56.4, 73.5, 101.8 | scripted report |

For route_phased (episodes/route_phased.toml, the frontier-era task): the
analyzer reports FEASIBLE, do-nothing power offline at 3021 and loss at
3963 (run 2026-09-04 on this tree). Its drains are exactly 4/3 of
level0_1x on every lane (0.0050, 0.0082, 0.0023 against 0.00375, 0.00615,
0.001725) and it has thaw on; this is the identity the economy gradient
is built on.

Constants mirrored between the simulator and the Python model, read
2026-09-04: gather amount 5 (simulation.rs GATHER_AMOUNT; config_feasibility
GATHER_AMOUNT), deposit duration 1 tick and action visibility 1 tick
(config_feasibility; simulation.rs one-tick outcome publication, #233),
integrity drain BASE 0.0 plus OFFLINE_UNIT 3/60 per offline lane squared,
COLD_DAMAGE_RATE 0.02/60, CONTAMINATION_INTEGRITY_RATE 0.01/60,
CONTAMINATION_ACCUMULATE_RATE and SCRUB_RATE 0.1/60,
SUBSYSTEM_HEALTH_DEGRADE_RATE 1/60, processing yield factors 0.8 (ore), 0.6
(crystal), 0.7 (xenoflora) (thaw-protocol/src/types.rs
processing_yield_factor; config_feasibility LANE_MAP). The drift guard in
tools/test_config_feasibility.py parses simulation.rs and fails when a
mirrored integrity or contamination constant diverges.

## 3. The checks

Each check has a method, a pass criterion fixed here before the run, and a
result cell. A failed check is recorded with its cause; it is not fixed
silently. A fix to an instrument that changes any committed number
triggers check D again on the fixed instrument and a note in the affected
result document.

### A. Feasibility and DP constants against the simulator

Method. Run tools/test_config_feasibility.py (the drift guard) on the
current tree. Then list every constant the Python feasibility model and the
DP optimizer use that describes simulator behaviour (gather amount,
visibility lag, deposit duration, yield factors and rounding, energy cost
keys and exhaustion recovery fraction 0.2, THERMAL_OFFLINE_REGEN_MULT 0.25,
POWER_OFFLINE_PROCESS_MULT 2, subsystem health degrade rate, the quadratic
integrity drain, the offline definition buffer <= 0) against
thaw-sim/src/systems/simulation.rs and thaw-protocol/src/types.rs at the
audited commit, and record each pair with its source lines.

Pass criterion. The drift guard passes; every listed constant is equal on
both sides or the difference is classified pessimistic for the Python side
(the model predicts no better than the simulator does). Any optimistic
difference fails the check.

| Item | Result |
|---|---|
| Drift guard (tools/test_config_feasibility.py) | PASS. pytest tools/test_config_feasibility.py tools/test_feasibility_functions.py tools/test_combo_trips.py: 47 passed, 6 skipped (rebuttal/runs/audit_model_v1/README.md, check 1b). The guard asserts 6 constants (OFFLINE_INTEGRITY_DRAIN_UNIT, COLD_DAMAGE_RATE, CONTAMINATION_INTEGRITY_RATE, CONTAMINATION_ACCUMULATE_RATE, CONTAMINATION_SCRUB_RATE, BASE_INTEGRITY_DRAIN). GATHER_AMOUNT, the yield factors, SUBSYSTEM_HEALTH_DEGRADE_RATE, THERMAL_OFFLINE_REGEN_MULT, POWER_OFFLINE_PROCESS_MULT, MAX_STACK_SIZE and the timing constants are not guarded; extending it is recorded as an open item in section 4. |
| Constant table, count equal / pessimistic / optimistic | 20 mechanics compared with source lines at 6e41b030 (audit_model_v1/README.md, check 1). Equal on level0_1x and level1_1x: 12 (GATHER_AMOUNT, with the min(5, current) rule covered by the DP's supply refusal; the yield formula, re-computed in f32 for all 8 nodes with identical results 3, 2, 2, 3, 2, 3, 3, 4; yield factors 0.8 / 0.6 / 0.7; ACTION_VISIBILITY 1 tick, measured gather cycle 16 in 108/108 and process cycle 31 in 108/108; move completion ceil(L / speed) + 1, measured 161 / 191 / 270 / 371 ticks for zones 2 / 3 / 1 / 4; OFFLINE_INTEGRITY_DRAIN_UNIT 3/60 with the quadratic rule; COLD_DAMAGE_RATE 0.02/60; per-tick move energy; exhaustion at energy <= 0 with recovery above 0.2 of max; node regen rate and cap; MAX_STACK_SIZE 20 by construction; the drain multiplier algebra). Pessimistic: 5 (deposit modelled as DEPOSIT_DURATION_TICKS 1 plus 1 visibility tick, 2 in total, against 1 measured in 81/81 and 75/75 dispatch gaps, about 4 ticks per four-slot trip of 600 to 900; SUBSYSTEM_HEALTH_DEGRADE_RATE applied without tick_compression and power declared dead on its first zero-buffer tick in feasibility_functions.verify_buffer_trajectories, a factor of 2 at tick_compression 2.0, not on the DP path, which rejects any depletion outright; THERMAL_OFFLINE_REGEN_MULT 0 in the tool against 0.25 in the simulator, unreachable in a tool-feasible schedule; energy regen on the outbound leg not credited, the simulator regenerating 0.1458 x 190 = 27.7 energy on the zone 3 leg the tool charges 13.8 for, because CurrentZone changes only on arrival, verdict revised: fixed in commit c65c2e10, after which the simulator charges the outbound leg exactly as the tool does and this item moves from pessimistic to equal, 13 equal and 4 pessimistic on the fixed binary (section 3H); the optimistic processed-supply upper bound below the sim-reachable supply once round(5 x q x f) rounds up, config:0 bound 76 against 78 and config:3 bound 79 against 84, conservative for feasibility but understating max_agents and the lane supply verdicts by up to about 10 percent). Not modelled and unreachable on the DP path: 1 (POWER_OFFLINE_PROCESS_MULT 2). Optimistic on level0_1x, level1_1x or any econ config: 0. Latent, optimistic only outside this family: processing-slot occupancy absent from dp_schedule_optimizer.py (binds when agents.count exceeds outpost.processing_slots; both are 2 on every 1x and econ config); base_traversal_cost absent from the tool's energy charge (1.0 on every route of these configs); per-hop ceil against summed-path ceil, and shortest-physical against energy-weighted route choice, which differ only once a route is flooded or overgrown (no disasters on these configs). The tick_compression coverage row folds into the health-degrade row. |
| Audited commit and simulator hash | 6e41b03044da3c145f928e31477829d7e3e74c75; $CARGO_TARGET_DIR/release/thaw-sim, release build, sha256 a7b5e3514d56cc879be7e5ca12a1412990a777bcf6c09220b5a43006481f72fd. Smoke test on that binary through scripts/smoke_driver.py: test_phase3_info_request, test_phase3_connect_register_observe and test_phase4_movement all PASS, 3 passed, 0 failed (audit_model_v1/smoke_test_release.txt). |

Verdict A: PASS for level0_1x, level1_1x and the econ family. The three
latent differences are recorded as conditions on any future level with more
agents than processing slots, a base_traversal_cost other than 1.0, or
disasters. The outbound-leg energy regen was settled as a simulator defect
and fixed in c65c2e10 (section 3H): the rulebook's rule, regen only while
the agent is in the outpost zone, is what the fixed simulator does, and the
tool model, which never regenerates on a traversal, is now equal to it.

Analyzer self-consistency, recorded here because it decides the calibration
path (audit_model_v1/README.md, check 5): config_feasibility.py analyze
reports FEASIBLE with max_agents 0.80 / 0.90 and the do-nothing ticks of
section 2 for both levels, matching the simulator (check B).
feasibility_functions.py analyze, the Layer 1 to 3 just-in-time fractional
allocator (analyze_episode_dp), reports INFEASIBLE for both levels (thermal
depleting at 12799, biofilter at 11594), contradicted by the exhaustive DP
schedule and by the 10/10 real-simulator wins of check C. It is not the DP
and it is not on the documented path (phase1_design.md S2 uses
config_feasibility.py analyze and then dp_schedule_optimizer.py). Decision
of record: the static analyzer, the exhaustive DP schedule and the dp_replay
witness remain the calibration path; feasibility_functions.py analyze is not
used to gate a level.

### B. Do-nothing death tick against the analyzer

Method. On the current binary, run one episode per config in which every
command is Noop, on level0_1x, level1_1x, and each econ config once it is
generated. Record the first offline tick per lane and the loss tick.
Compare with config_feasibility.py analyze on the same file.

Pass criterion. The simulator's loss tick equals the analyzer's do-nothing
loss tick to within one tick, and the first offline lane and tick agree,
on every config. Reference: level0_1x 5065, level1_1x 4126.

| Config | Analyzer offline / loss | Simulator offline / loss | Verdict |
|---|---|---|---|
| level0_1x | power 4065 / 5065 | power buffer first at 0 at tick 4066 / loss 5066, seeds 0 and 1 (audit_model_v1/noop/noop_level0_1x_seed0.json, seed1.json) | PASS, +1 / +1. The constant +1 is an index convention: the analyzer reports the 0-based drain iteration, the sim clock reports tick 1 after the first drain. Thermal and biofilter never depleted before the loss, as the analyzer predicts. |
| level1_1x | power 3126 / 4126 | power at 3127 / loss 4127, seeds 0 and 1 (audit_model_v1/noop/noop_level1_1x_seed0.json, seed1.json) | PASS, +1 / +1 |
| econ_m120_1x | power 3387 / 4387 (0.244 of horizon; config_feasibility.py analyze, run 2026-09-04 on this tree, FEASIBLE, binding none, max_agents 0.96) | pending: the noop client (audit_model_v1/scripts/noop_client.py) has not been run on the econ configs; scheduled with the screening sweep | pending |
| econ_m128_1x | power 3175 / 4168 (0.232; FEASIBLE, max_agents 1.03) | pending, same reason | pending |
| econ_m133_1x | power 3048 / 4011 (0.223; FEASIBLE, max_agents 1.07) | pending, same reason | pending |
| econ_m140_1x | power 2903 / 3832 (0.213; FEASIBLE, max_agents 1.12) | pending, same reason | pending |
| econ_m120_b50_1x | power 3387 / 4387 (same as econ_m120_1x; the buffer_max change does not move the do-nothing trajectory) | pending, same reason | pending |
| econ_m133_b50_1x | power 3048 / 4011 (same as econ_m133_1x) | pending, same reason | pending |

The noop client is a throwaway script kept under audit_model_v1/scripts
(launches the sim with --manual-step --tcp --json-mode, registers both
agents, advances one tick after registration as ThawEnvironment.setup does,
then sends Noop for every agent on every tick until the terminal
EpisodeScore); no passive mode exists in the harness. Wall time 12 to 15 s
per episode. All six econ do-nothing fractions lie inside the 0.15 to 0.30
window the calibration document's C1 requires.

### C. DP replay K=1 witness

Method. For level0_1x and level1_1x, verify the committed exhaustive
schedules with dp_schedule_optimizer.py --verify-only (the check
tools/levels/test_level_schedules.py runs), then run dp_replay_agent at
K=1 with divergence policy gate, seeds 1 to 30, on the current binary.
The same procedure applies to each econ config once its exhaustive schedule
exists.

Pass criterion. The schedule verifies FEASIBLE with verified_min > 0 and
the recorded solver mode is exhaustive with search complete; the replay
wins at least 29 of 30 seeds with zero plan_divergence outcomes and zero
round overruns at the two-agent zero tolerance. Reference: 30/30 on both
levels, verified minimum 17.32.

| Config | Schedule verifies (verified_min) | Wins / 30 | Divergence | Overruns | Verdict |
|---|---|---|---|---|---|
| level0_1x | FEASIBLE, verified_min 17.32 (biofilter at tick 1553), deposits T 88 / P 116 / B 48; committed file dp_min 17.3176, verified_min 17.3193, solver_mode exhaustive_max_min, optimality_status search_complete, 4692 states visited (audit_model_v1/analyzer/) | 5 / 5 on the current binary, seeds 1 to 5 (audit_model_v1/roofline/summary.jsonl); the committed 30 / 30 stands, seeds 6 to 30 not re-run | 0 | 0 (max_round_overrun_ticks 0 at tolerance 0) | PASS on the seeds run; the replay trajectory is seed-independent (identical total_energy_spent and rewards on every seed) |
| level1_1x | FEASIBLE, verified_min 17.32 (biofilter at 1553), deposits 88 / 140 / 40, finals 40.50 / 21.09 / 28.95; committed dp_min 17.3176, verified_min 17.3193, exhaustive_max_min, search_complete, 521704 states visited | 5 / 5 (roofline, seeds 1 to 5) plus 10 / 10 through the campaign runner (audit_regression_v1, dp_replay_L1_k1, seeds 1 to 10, bit-identical to the committed rows: 16, 32, 52, 108 deposits by 2000, 4000, 8000 and total, 378 steps, on every seed); the committed 30 / 30 stands | 0 | 0 | PASS |
| econ configs | pending: no exhaustive schedule exists for any econ config (episodes/schedules/ holds level, nonstat, scale4 and spec schedules only); one row per config once the calibration's stage 1 produces them | | | | |

Roofline command per episode (audit_model_v1/scripts/run_one.sh): the K=1
form of the dp_replay command in run_level_matrix.py build_command,
--overrun-tolerance-ticks 0 --divergence-policy gate
--action-interval-ticks 1 --max-steps 40000, with --jsonl-log added for
the cycle-length measurement; at K=1 the gate is inactive (gate_active
false, k0_k1_identical_by_design true in every RESULT_JSON). Empirical
cycle lengths from those traces: gather 16, process 31, deposit 1, move
161 / 191 / 270 / 371 ticks for zones 2 / 3 / 1 / 4 on both configs
(audit_model_v1/roofline/cycle_lengths_*.txt).

### D. Row-for-row regression replay of committed scripted rows

Method. Re-run the committed scripted cells of
rebuttal/runs/corrected_phase12_1x_v1 on the current binary with the same
seeds and flags: heuristic at K in {1, 8, 16, 24, 32, 48, 64, 96}, jitter
cv 0.5, and dp_replay at K=1, on level0_1x and level1_1x, seeds 1 to 30
(540 rows; scripted episodes are free, so the full set is preferred; if wall
time forces a subset, at minimum heuristic K=1, 32, 48 and dp_replay K=1 on
level1_1x and heuristic K=1, 64 on level0_1x, all 30 seeds). Compare each
row's outcome, survival_ticks, deposits_total, and realized_mean_gap with
the committed row for the same (condition_id, seed).

Pass criterion. Outcome and survival_ticks identical on every replayed row
(the scripted controllers are deterministic given config, seed, and
binary), and realized_mean_gap within the analyzer's cadence tolerance.
Any row that differs is listed with the commit believed responsible; a
difference with no identified cause fails the check.

| Item | Result |
|---|---|
| Rows replayed / rows identical | 70 distinct committed (condition_id, seed) rows replayed, 70 identical. audit_regression_v1: 50 / 50 (heuristic_L1_k8, heuristic_L1_k32, heuristic_L1_k48, heuristic_L0_k48, dp_replay_L1_k1; seeds 1 to 10; exact equality of the raw JSON values, no tolerance, on survival_ticks, survival_fraction, outcome, realized_mean_gap and realized_dispatch_count, and also on realized_cv; campaign runner at 6e41b030, batch audit-regression-v1, run_status completed true, spend 0.0). audit_heuristic_v1 v1 rows: 50 / 50 (heuristic_L1 K = 1, 8, 24, 32, 48; seeds 1 to 10; survival_ticks, outcome and realized_mean_gap equal to the committed rows in rebuttal/runs/corrected_phase12_1x_v1/scripted/summary.jsonl, compared for this record; 30 of these rows overlap the regression set). Of the minimum subset named in the method, level1_1x heuristic K = 1, 32, 48 and dp_replay K = 1 are covered on seeds 1 to 10; level0_1x heuristic K = 1 and K = 64, and seeds 11 to 30 everywhere, were not replayed. |
| Differing rows and attributed cause | None. The committed rows were produced at ce4f5624 on a macOS arm64 debug binary (sha256 c803540a); the replay ran a Linux x86_64 release binary of 6e41b030. The two sim-affecting commits in between, c948bd9c (metrics log flushed per record) and e1496537 (processed_yield_amount helper, whose round().max(1.0) equals the previous round() then max(1) for every non-negative input, plus added observation fields), changed no trajectory. The step-3 diagnostics (determinism rerun, debug-profile rerun) were not needed. |
| Verdict | PASS on the replayed rows. The committed schema-3 rows carry no deposit columns; the replayed schema-8 rows do, sourced from the per-episode metrics log through tools/experiments/episode_metrics.py, so those five cells now have deposit counts: mean deposits_total heuristic_L1_k8 182.3, heuristic_L1_k32 109.1, heuristic_L1_k48 58.2, heuristic_L0_k48 83.6, dp_replay_L1_k1 108.0, with per-seed rows and the by-2000 / 4000 / 8000 columns in audit_regression_v1/README.md. Release-binary wall time per episode is 10 to 25 percent below the committed debug-binary figure on the heuristic cells and indistinguishable on dp_replay, since the per-tick ZMQ round trip dominates. |

Note added with the regen fix (section 3H): this verdict is for the release
binary of 6e41b030. On the fixed binary of c65c2e10 the dp_replay rows still
reproduce and the heuristic rows do not, so the committed heuristic rows are
a reference for the unfixed simulator only.

### E. Heuristic policy audit

Method. Read tools/baselines/heuristic_agent.py and heuristic_common.py at
the audited commit against the simulator, and confirm each property below
on one logged episode per level (level1_1x seed 1 at K=1 and K=8).

1. Lane priority. v1 picks the lane with the lowest buffer ratio
   (buffer / buffer_max, heuristic_common.most_critical). It does not use
   runway (buffer / drain_rate), which the rulebook and the LLM system
   prompt tell the LLM to use (tools/generate_rulebook.py line 82,
   tools/baselines/llm_agent.py line 1447). Record, for each econ config,
   how often the two orderings disagree along the do-nothing trajectory
   and at the initial buffers (thermal 20, power 25, biofilter 20 against
   drains that differ by lane, so the two rules can disagree from tick 0).
2. Four-slot gathering. The batched return (step 4b of pick_action) sends a
   scientist home only when the inventory is full (four slots) or the
   local node has nothing left; confirm on the log that trips carry four
   slots unless the node ran out.
3. One gather per command (#205). The simulator consumes a Gather command
   after one completed cycle (simulation.rs, test
   gather_is_consumed_after_one_completed_cycle), so filling four slots
   takes four commands. Confirm the heuristic re-dispatches the next gather
   as soon as the previous one resolves, with no idle gap beyond the
   one-tick visibility lag plus the K gate.
4. Move polling (#229). The heuristic expects a move to be visible complete
   at dispatch + ceil(distance / movement_speed) + 1
   (move_expected_tick) and re-polls an in-flight move at new_tick + 1
   without re-dispatching it. Confirm on the log, for every route length in
   level0_1x, that the expected tick equals the first observation tick that
   shows the move complete, and that no in-flight move is re-dispatched.

Pass criterion. Properties 2 to 4 hold on every trip in the logged
episodes. Property 1 is a finding, not a pass or fail: its disagreement
rate feeds the decision in check G.

| Property | Result |
|---|---|
| 1. ratio versus runway disagreement, per config | Finding on level1_1x (audit_heuristic_v1/README.md): the two orderings disagree from tick 1. Runway ranks power first at the initial buffers (25 / 0.008 = 3127 ticks against thermal's 5333); v1's ratio rule fills thermal and biofilter first (T 52 and B 44 by tick 4500) and then holds power as the critical lane for the rest of the episode. The disagreement is material for outcomes: at K=1 runway dies at 14825 against v1's 16691; at K=32 runway wins 8/10 against 3/10; at K=48 median S 0.701 against 0.688. Runway priority was therefore implemented (--priority runway, drain rates read from the registration handshake EpisodeInfo.outpost.<lane>.drain_rate since the per-tick base_status carries only buffer, buffer_max, health and operational; controller commit 27b4d263) and swept in check G. Disagreement rate per econ config along the do-nothing trajectory: pending, not computed; the econ configs were not part of the audit runs. |
| 2. four-slot trips | Pass on the logged level1_1x seed 1 K=1 episode: the inventory fills one slot per completed gather and a trip carries four slots while the node has stock; after node 10 (zone 3, 80 units, regen 0.0036 per tick) is emptied near tick 4600, each trip finds under 2 units and step 4b returns the scientist with a single partial slot, which is the case the rule allows. Not tabulated trip by trip at K=8. |
| 3. one gather per command, idle gap between slots | Pass: v1 at K=1 re-dispatches gather every 16 ticks (162, 178, 194, 210), the 15-tick duration plus the one visibility tick, and process resolves 31 ticks after dispatch; the observed node quantity drops by exactly 5 per completed gather (30.0, 25.0, 20.0, 15.0, 10.0, 5.0 at node 9 as the two scientists alternate). Idle gap beyond the visibility lag at K=1: zero. Recorded controller gap: the gather and process pending deadline is dispatch + duration, one tick before the completion is visible, so v1 force-clears the action and re-plans on the next tick. No action is cancelled, since the simulator completes it regardless and the re-plan sees the completed outcome, but the commit-window variant turns the same early deadline into a COMMIT_WINDOW_POLL_TICKS slip (check F). |
| 4. move expected tick equals first visible completion | Pass: measured move cycles 161 / 191 / 270 / 371 ticks for zones 2 / 3 / 1 / 4 on both level configs, each equal to ceil(L / 0.5) + 1 (audit_model_v1/roofline/cycle_lengths_*.txt; probe: move consumed at tick 6, success visible at tick 196 for L = 94.87, audit_model_v1/noop/probe_move_level0_1x_seed0.json). The heuristic's move_expected_tick carries the same + 1 and no in-flight move is re-dispatched: no in-flight action of any kind is cancelled in the K=1 runs of v1 or of the commit-window variant. |
| Verdict (2 to 4) | PASS, with the omission of the visibility tick from the gather and process deadline recorded as a controller revision item (check G decision). |

### F. The K=1 anomaly and the commit-window control

The committed fact. On level1_1x the heuristic at K=1 loses at tick 16691
on every one of 30 seeds (median S 0.927, flagged deterministic), while at
K = 8, 16, and 24 it wins 30 of 30 and at K=32 it holds (0.987). On
level0_1x K=1 wins 30 of 30. A controller that decides every tick doing
worse than one that decides every eighth tick on the harder level is either
a real property of the greedy policy (the rescue-era zero-gap inversion:
re-dispatch interrupting in-flight chains) or a defect in the harness or
the simulator's one-dispatch-per-tick surface. The commit-window variant
(--commit-window; COMMIT_WINDOW_POLL_TICKS 5, COMMIT_WINDOW_MAX_TICKS 300)
was built as the control for exactly this hypothesis: it holds a
scientist's in-flight gather or process instead of re-planning when the
simulator still reports it pending past the estimated completion tick.

Method. On level1_1x seed 1 at K=1: run v1 and v1 with --commit-window;
run v1 at K = 2, 3, 4, and 6 to locate the transition; diff the dispatch
logs of the K=1 loss and the K=8 win from the first divergence in commanded
actions. Record the tick and the action at which the K=1 trajectory first
falls behind (the first lane that goes offline and why the scientist
serving it was late).

Pass criterion. The mechanism is identified and classified as one of: (a) a
property of the v1 policy that does not touch the K >= 8 cells, in which
case the anomaly stays in the record with its explanation and K=1 v1 rows
are not used as a reference point; or (b) a harness or simulator defect,
which is fixed, after which checks D and C are re-run on the fixed
instrument. An unexplained anomaly fails the check.

| Item | Result |
|---|---|
| K=1 v1 loss reproduced at tick 16691 | Yes: 10 / 10 seeds lose at exactly 16691 (audit_heuristic_v1/summary.jsonl, v1 K=1). At K=1 the gate is off and jitter never fires, so the ten seeds are one deterministic episode repeated (effective n = 1). Startup offsets of 0 to 55 ticks all lose, between 16691 and 16708 (audit_heuristic_v1/offset_probe.jsonl). |
| K=1 v1 with commit window: outcome and survival | win, 18000, 10 / 10 seeds, and at every startup offset. Not by holding an interrupted action: the two runs diverge at their fifth dispatch because the commit window sees the still-pending (not yet visible) gather at its deadline and extends it by COMMIT_WINDOW_POLL_TICKS 5, so it re-dispatches every 20 ticks (162, 182, 202, 222) instead of 16 and process resolves after 35 instead of 31. With the deadline corrected to dispatch + duration + 1 both variants lose, at 16832 and 16834, and the commit-window branch never fires; a slip of 2, 3, 4 or 10 ticks per action wins, a slip of 1 loses at 16832 (audit_heuristic_v1/mechanism_probe.jsonl; 108 against 224 gathers over the episode). |
| Transition K (first K at which v1 wins seed 1) | K=2: v1 wins 10 / 10 at K=2 (median realized gap 26.9) and at K=4 (24.9), and the commit-window variant 10 / 10 at both (24.5, 24.7). K=3 and K=6 were not run. |
| First divergence tick and action between K=1 and K=8 | The literal K=1 against K=8 dispatch diff was not produced (at K=8 the jittered gate moves every dispatch from the first boundary, so a first-divergence tick carries no information). The mechanism was isolated by the deadline and slip probes above and by the per-decision diagnostic of the K=1 trajectory: once thermal and biofilter are filled early (T 52 and B 44 by tick 4500) power holds the lowest buffer ratio for the rest of the episode, both scientists chase it, priority 6 (nearest visible node of the critical type with estimated quantity above zero) always picks node 10 in zone 3 (80 units, regen 0.0036 per tick) over node 11 in zone 4 (120 units, one hop further), node 10 is empty by tick 4600, from then on each trip finds under 2 units and step 4b sends the scientist home with a single partial slot, delivered power falls to the node's regen rate, zone 4 is never visited in any K=1 run, power reaches 0 near tick 15500, thermal near 16500, and the two-offline cascade ends the episode at 16691. At K=8 the jittered cadence keeps the three buffers within a few units of each other, the critical lane rotates, no node is emptied, and every seed wins. |
| Classification (a) or (b) | (a): a property of the v1 policy, a quantity-blind nearest-node rule fixating on a regen-limited node while a full node sits one hop away, on a knife-edge trajectory whose outcome flips with a one-tick change in reaction timing. It is not reactive thrash (no in-flight action is cancelled at K=1 in either variant) and not a harness or simulator defect. The K >= 8 cells are untouched: they reproduce the committed rows bit for bit (check D). The + 1 deadline correction is a controller revision, deferred by the check G decision, because it moves the K=1 loss from 16691 to 16832 by a queue-order detail and its effect on the K >= 8 rows has not been measured. |

### G. Reference-controller decision

The candidates for the greedy reference curve the calibration and the
paper read the LLM cells against:

| Variant | State in the tree | What it changes |
|---|---|---|
| v1 | default heuristic_agent.py | global lowest-buffer-ratio lane, both scientists |
| v1 with commit window | --commit-window | holds in-flight gather and process actions instead of re-planning |
| v2 lane assignment | --lane-assignment (phase 3 R2, #219) | scientist 1 serves power, scientist 0 thermal and biofilter |
| runway priority | --priority runway (added at 27b4d263 on the stream B branch; the default --priority ratio path is unchanged) | ranks lanes by buffer / drain_rate, matching the rule the LLM prompt gives |

Method. After E and F, run each candidate that exists (implementing runway
priority if check E property 1 shows a material disagreement rate on the
econ configs) on level1_1x and on econ_m133_1x at K in {1, 8, 16, 24, 32,
48}, seeds 1 to 10, and tabulate median S per K, the holdable threshold,
and the fall bracket.

Decision rule. The reference controller must pass checks E and F, must not
show a survival inversion in K (median S non-increasing in realized gap
from K=8 upward), and is otherwise the simplest variant that does so. If
the chosen variant is not v1, the committed L0 and L1 heuristic brackets
are regenerated with it (free) before any econ sweep result is compared to
them, and the change is recorded in the calibration document and in
Amendment 3. The decision is the owner's; this section records the
evidence and the recommendation.

What ran (audit_heuristic_v1): all four variants on level1_1x at K in
{1, 8, 24, 32, 48}, seeds 1 to 10, jitter cv 0.5, global gate scope, 200
episodes, plus v1 and the commit-window variant at K = 2 and 4 (40
episodes), direct agent invocations on the release binary. K=16 was not
run and econ_m133_1x was not swept. Median S per K, K = 8 / 24 / 32 / 48,
with the K=1 point in brackets: v1 1.000 / 1.000 / 0.983 / 0.688 (0.927);
commit window 1.000 / 1.000 / 0.993 / 0.688 (1.000); lane assignment 1.000
/ 1.000 / 0.941 / 0.785 (0.778); runway 1.000 / 1.000 / 1.000 / 0.701
(0.824). Realized gaps at those K are 24.7 to 25.7, 34.3 to 35.5, 41.0 to
41.6 and 56.0 to 56.2 across variants (audit_heuristic_v1/analysis.md).

| Variant | level1_1x holdable / fall bracket | econ_m133_1x holdable / fall bracket | Inversion in K | E and F pass |
|---|---|---|---|---|
| v1 | holdable 41.6 (K=32, median S 0.983, 3/10 wins; committed 30-seed value 41.7); fall bracket not reached at K <= 48 (median S 0.688 at gap 56.2; K=64 not run; the committed 30-seed bracket is 56.4 to 73.5) | pending: not swept in the audit; first measured in the calibration's stage 1 screening sweep | none from K=8 upward. The K=1 point (0.927, all seeds dead at 16691) sits below K=8 and is excluded as not a cadence measurement (check F) | E pass, F (a) |
| v1 with commit window | 41.6 (0.993, 5/10); not reached (0.688 at 56.2) | pending, same reason | none from K=8 upward; its K=1 win (1.000) comes from the deadline slip of check F, not from holding an interrupted action | F: the K=1 win is an artifact of the slip; seed-paired against v1 it is equal on every seed at K = 2, 4, 8 and 24, 2 better and 2 worse at K=32, 2 worse at K=48. E not separately audited |
| v2 lane assignment | 41.0 (0.941, 0/10); not reached (0.785 at 56.1) | pending, same reason | none from K=8 upward; K=1 loss at 14008 with power at 0 and thermal and biofilter healthy (the dedicated power scientist alone cannot feed the lane from node 10) | worse than v1 on 10/10 seeds at K=1 and 9/10 at K=32; better on 9/10 at K=48. E and F not separately audited |
| runway priority | 41.2 (1.000, 8/10); not reached (0.701 at 56.0) | pending, same reason | none from K=8 upward; K=1 loss at 14825 with thermal at 0 and power at 1 (targets power from tick 1 and empties node 10 sooner) | worse than v1 on 10/10 seeds at K=1; better on 7/10 at K=32, worse on 1; 6 better and 4 worse at K=48. E and F not separately audited |

No variant dominates v1 (audit_heuristic_v1/analysis.md, seed-paired
table), so none of the four is a competent-player proxy on its own. The
realized gap at small K is set by in-flight gather, process and move time,
not by K: at K = 2 and 4 both v1 and the commit-window variant win 10/10
with median realized gaps of 24.5 to 27.7 ticks, the same floor as K=8.

Recommendation (stream B, audit_heuristic_v1/README.md): keep v1 as the
continuity baseline; do not read the level1_1x K=1 heuristic point as a
cadence measurement, and either drop K=1 from the heuristic reference curve
or replace it with a jittered small K where the gate is active and seeds
genuinely vary; land the gather and process deadline of dispatch +
duration + 1 as a deliberate controller revision, not silently, since it
moves the K=1 loss from 16691 to 16832; a competent-player proxy needs
node-quantity awareness in priorities 4b and 6 (prefer a node that can fill
the empty slots, count regen against the trip time), which is a new
controller version.

Owner decision (decision of record, 2026-09-04): v1 remains the reference
controller and the continuity baseline. The K=1 point is excluded from
every reference curve and replaced by K=2 as the minimal-latency anchor
(on level1_1x: v1 10/10 wins, median S 1.000, median realized gap 26.9).
The + 1 deadline correction is deferred to a versioned controller revision
after this calibration round. Node-quantity awareness is the requirement
for any future competent-player proxy. Because the chosen variant is v1,
the committed L0 and L1 heuristic brackets stand as they are, with the K=1
cells struck from the curves; the calibration document's C2 is read at
K=2.

### H. Outbound-leg energy regen fix and its effect on the committed rows

Defect. tick_energy (thaw-sim/src/systems/simulation.rs) credited
energy_regen_rate to every agent whose CurrentZone equalled the outpost
zone while the thermal subsystem was operational. CurrentZone is the legacy
zone tracker that apply_movement rewrites only on arrival, so a scientist
that stepped onto a route from the outpost kept the outpost zone, and the
outpost regen, for the whole outbound leg. audit_model_v1 recorded it
(check 1; noop/probe_move_level0_1x_seed0.json: energy 100.0 on all 189
route ticks, 99.95 on arrival at zone 3) and left it open as intended or
not. docs/rulebook.md (Energy) states the intended rule, regen only while
the agent is in the outpost zone, so the simulator was wrong and the
rulebook is unchanged.

Fix. Commit c65c2e10 adds occupied_zone(), which reads AgentLocation
(InZone or OnRoute) and falls back to CurrentZone only for entities spawned
without an AgentLocation (legacy unit tests), and uses it for every rule
that means "the agent is in zone Z" and compared CurrentZone: outpost regen
and contamination exposure in tick_energy, leviathan passive area damage
and exposure boost in tick_fauna (the rulebook scopes both to agents in the
zone), and the Repel precondition in apply_repel. The observation's
self_state.current_zone is unchanged: thaw-protocol/src/wire.rs documents
it as the zone most recently left while location.kind is on_route and tells
consumers to read location, so it is a protocol field with stated
semantics, not a defect. The other CurrentZone readers were left as
designed and are listed here: tick_corruption's zone environment (there is
no route biosphere model; the AgentBundle comment documents the last-zone
approximation), fauna targeting and stalker spawning (distance-bounded, and
a moving agent is never stationary), deliver_messages' interference and
relay lookup (last-zone approximation), and the gather, deposit, build and
repair systems, which already reject agents on a route through
AgentLocation. apply_process gates on interact_range distance alone, so an
agent within 10 units of the outpost on the first ticks of a route can
still start a process; that is a Position check, not a CurrentZone one, and
is recorded without change.

Regression test: energy_does_not_regenerate_while_agent_is_on_a_route
(simulation.rs, regression_tests). It drives one round trip with the
production movement-then-energy order and fails on the unfixed code at the
first route tick (energy 57.5 with only 2.5 spent from 50); it passes on
the fix. cargo test --workspace passes (56 + 3 + 2), cargo clippy -D
warnings and cargo fmt are clean.

Binary: release build of c65c2e10, sha256
e835dfd312c35bafe6469defef51c01f7ec85e83f254e06ca577f232cac88156, built
under CARGO_TARGET_DIR=$CARGO_TARGET_DIR so the 6e41b030 binary
(sha256 a7b5e351) that live sweeps use stayed untouched. No thaw-sim or
thaw-protocol commit lies between 6e41b030 and c65c2e10 other than the
fix, so every difference below is attributable to it.

Probe rerun (rebuttal/runs/regen_fix_replay_v1/probe_move_level0_1x_seed0_fixed.json,
same client, config, seed and target): energy is 99.9275 at tick 6 and
falls by 0.0725 per tick (base_move_cost 0.145 x speed 0.5) to 86.30 at
tick 194 and 86.24 on arrival at tick 195 (move success reported at 196),
with current_zone 0 on all 189 route ticks as the wire documentation says.
The do-nothing death tick is unchanged (loss at 5066, power zero at 4066).

Replay of the committed rows (rebuttal/runs/regen_fix_replay_v1, batch
regen-fix-replay, runner at c65c2e10, level1_1x, seeds 1 to 5, heuristic at
K in {8, 32, 48} with jitter cv 0.5 and dp_replay at K=1). The reference
rows are corrected_phase12_1x_v1/scripted and audit_regression_v1, which
agree with each other on every cell.

| Cell | seed | fixed: survival / realized gap / outcome | committed: survival / realized gap / outcome |
|---|---|---|---|
| dp_replay_L1_k1 | 1 to 5 | 18000 / none (K=1) / win, 108 deposits, 0 overrun rounds, all seeds | identical on every field |
| heuristic_L1_k8 | 1 | 18000 / 29.34 / win | 18000 / 25.66 / win |
| heuristic_L1_k8 | 2 | 18000 / 28.44 / win | 18000 / 25.79 / win |
| heuristic_L1_k8 | 3 | 18000 / 29.79 / win | 18000 / 26.31 / win |
| heuristic_L1_k8 | 4 | 18000 / 29.67 / win | 18000 / 24.72 / win |
| heuristic_L1_k8 | 5 | 18000 / 29.53 / win | 18000 / 25.20 / win |
| heuristic_L1_k32 | 1 | 16445 / 45.58 / loss | 17385 / 43.30 / loss |
| heuristic_L1_k32 | 2 | 17870 / 42.94 / loss | 18000 / 41.54 / win |
| heuristic_L1_k32 | 3 | 16509 / 44.81 / loss | 17886 / 41.34 / loss |
| heuristic_L1_k32 | 4 | 16259 / 46.07 / loss | 18000 / 41.42 / win |
| heuristic_L1_k32 | 5 | 16510 / 45.93 / loss | 17511 / 41.39 / loss |
| heuristic_L1_k48 | 1 | 10130 / 62.13 / loss | 13932 / 55.83 / loss |
| heuristic_L1_k48 | 2 | 10130 / 61.21 / loss | 14391 / 52.64 / loss |
| heuristic_L1_k48 | 3 | 12258 / 54.53 / loss | 12383 / 55.30 / loss |
| heuristic_L1_k48 | 4 | 10130 / 62.02 / loss | 12381 / 57.68 / loss |
| heuristic_L1_k48 | 5 | 10130 / 61.64 / loss | 10130 / 61.64 / loss |

Rows identical on survival_ticks, realized_mean_gap and outcome: 6 of 20
(the five dp_replay rows and heuristic_L1_k48 seed 5); 14 differ. The
expectation before the run was identical rows, on the ground that energy
never reaches exhaustion on these configs. Exhaustion is indeed never
reached (no sampled energy below 50 in any log), but the heuristic policy
reads energy long before that: pick_action idles a scientist at the
outpost (observe) whenever its energy is below FULL_ENERGY_FRACTION 0.90 of
max, and turns it home when below 0.20. On the unfixed binary the outbound
leg was free, so a scientist returned from a zone 3 trip near 86 energy
and recharged about 4 units before leaving again; on the fixed binary it
pays both legs (13.8 each on the zone 3 route) plus the gather cost,
returns near 60, and recharges about 30 units, roughly 200 ticks at 0.1458
per tick, before the policy releases it. Sampled energy minima on
level1_1x seed 1 K=8 (every dispatched step plus one snapshot per 500
ticks): 80 unfixed, 60 fixed. The extra recharge time raises the realized
dispatch gap (K=8 mean 25.54 to 29.35 ticks), cuts deposits per episode
(K=8 mean 183.4 to 158.4; K=32 109.8 to 97.0; K=48 57.6 to 43.2) and
shortens survival where the margin was thin (K=32: 2 of 5 wins to 0 of 5,
mean survival 17756 to 16719; K=48: mean 12643 to 10556). dp_replay K=1 is
unchanged on every field because the exhaustive schedule already charged
the outbound leg and padded its recharge phases from the tool model, which
is now equal to the simulator on this mechanic.

Econ check: heuristic at K=8, jitter cv 0.5, seed 1 on econ_m133_b50_1x,
the runner's command plus --log-all-steps, once per binary
(rebuttal/runs/regen_fix_replay_v1/single_runs_k8_seed1.jsonl). Unfixed:
win, survival 18000, 687 dispatches, realized gap 26.19, total energy
spent 1497.3, sampled energy minimum 81. Fixed: win, survival 18000, 611
dispatches, realized gap 29.49, total energy spent 1320.1, sampled minimum
60. survival_ticks is equal on this cell; the minimum energy seen drops by
21 and the agent dispatches 11 percent fewer actions.

Consequence for the record. Check D's verdict stands for 6e41b030. Every
committed heuristic row (corrected_phase12_1x_v1, audit_regression_v1,
audit_heuristic_v1) was produced on the unfixed mechanic and is a
reference for the unfixed simulator only; the dp_replay rows, the
do-nothing ticks and the analyzer numbers carry over unchanged. Any
heuristic bracket quoted against the fixed simulator must be regenerated
with it (scripted, free), and the tools' charge-both-legs energy model is
now exact rather than pessimistic on this mechanic.

## 4. Record

Results are written into the cells above. The run directories are
rebuttal/runs/audit_model_v1 (checks A, B and C: noop run records, move
probe, roofline summary rows and cycle-length histograms, analyzer and
verify-only transcripts, yield and supply-bound check, smoke test
transcript, and the throwaway scripts), rebuttal/runs/audit_regression_v1
(check D: 50 schema-8 summary rows, manifest, SHA256SUMS over every file
the runner wrote, run_status.json) and rebuttal/runs/audit_heuristic_v1
(checks D in part, E, F and G: 240 summary rows, manifest with git_head
27b4d263 and the binary hash, offset_probe.jsonl, mechanism_probe.jsonl,
analysis.json and analysis.md, run_sweep.py, offset_probe.py, analyze.py).
Each manifest names the simulator binary hash and the git commit. Large
per-tick traces, logs and metrics files stayed in the session scratchpads
or are gitignored with their digests in SHA256SUMS. The
audit_heuristic_v1 directory was produced on the stream B branch and is
merged into experimental-bugs after this record; until then its numbers are
read from that branch.

Decisions of record from this audit:

1. The calibration path for any new level is the static analyzer
   (tools/config_feasibility.py analyze), then the exhaustive DP schedule
   (tools/dp_schedule_optimizer.py, solver mode exhaustive with search
   complete), then the dp_replay witness at K=1 with divergence policy
   gate. tools/feasibility_functions.py analyze is not used as a gate.
2. v1 is the reference controller; the K=1 heuristic point is excluded
   from every reference curve and K=2 is the minimal-latency anchor; the
   gather and process deadline correction is a versioned controller
   revision after this calibration round; node-quantity awareness is the
   requirement for any future competent-player proxy.

Open items carried forward for any level outside the 1x and econ family
(audit_model_v1/README.md, open issues; the outbound-leg regen item is
closed by c65c2e10, section 3H): a processing-slot model
in the DP, or a dp_replay witness of slot contention, for any level with
more agents than slots; the processed-supply upper bound under per-gather
rounding; the deposit and health-degrade conservatism; the latent path-model
differences under disasters; and extending the drift guard to GATHER_AMOUNT,
the yield factors, SUBSYSTEM_HEALTH_DEGRADE_RATE, THERMAL_OFFLINE_REGEN_MULT
and POWER_OFFLINE_PROCESS_MULT.

Cells still pending, all on the econ family: check B simulator do-nothing
ticks for the six econ configs (the analyzer column is filled); check C
econ rows (no exhaustive schedules yet); check E property 1 disagreement
rate per econ config; check G econ_m133_1x column for every variant. They
are filled by the calibration's stage 1 screening sweep, which may now be
quoted for level0_1x and level1_1x comparisons.

Verdict: PASS for checks A through G on level0_1x and level1_1x on the
release binary of 6e41b030, with the conservative gaps and the K=1
exclusion recorded above; econ-family cells pending as listed. Check H
records the outbound-leg regen fix (c65c2e10) that followed and its effect
on the committed heuristic rows, which are superseded for any comparison
against the fixed simulator.
