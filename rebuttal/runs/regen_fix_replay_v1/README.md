# Replay of committed scripted rows on the outbound-leg regen fix (regen_fix_replay_v1)

Evidence for section 3H of `docs/experiments/instrument_soundness_2026_09.md`:
the simulator credited outpost energy regen to an agent for its whole
outbound leg because `tick_energy` compared `CurrentZone`, which only
changes on arrival, with the outpost zone. Commit `c65c2e10` reads
`AgentLocation` instead. This directory holds the rows produced on the fixed
binary so the committed heuristic rows can be compared against it.

- Simulator: `~/tg-inertia-fix/release/thaw-sim`, release build of
  `c65c2e10`, sha256 `e835dfd312c35bafe6469defef51c01f7ec85e83f254e06ca577f232cac88156`.
- Unfixed reference: release build of `6e41b030`, sha256
  `a7b5e3514d56cc879be7e5ca12a1412990a777bcf6c09220b5a43006481f72fd`. No
  thaw-sim or thaw-protocol commit lies between `6e41b030` and `c65c2e10`
  other than the fix.
- Every run is scripted (no LLM calls, no spend).

## Files

- `summary.jsonl`, `manifest.json`: campaign runner output for batch
  `regen-fix-replay` (`tools/experiments/run_level_matrix.py --family 1x
  --conditions heuristic_L1_k8,heuristic_L1_k32,heuristic_L1_k48,dp_replay_L1_k1
  --seeds 1-5 --max-attempts 1 --scripted-workers 6 --allow-unpushed`), 20
  rows. Compare with `rebuttal/runs/corrected_phase12_1x_v1/scripted/summary.jsonl`
  and `rebuttal/runs/audit_regression_v1/summary.jsonl` on
  (condition_id, seed).
- `probe_move_level0_1x_seed0_fixed.json`: the audit_model_v1 no-op client
  (`rebuttal/runs/audit_model_v1/scripts/noop_client.py`) rerun on the fixed
  binary with agent 0 sent to zone 3 at tick 5; `probe_trace` holds 400
  ticks of energy, location, current_zone and position. Compare with
  `rebuttal/runs/audit_model_v1/noop/probe_move_level0_1x_seed0.json`.
- `single_runs_k8_seed1.jsonl`: RESULT_JSON rows of the heuristic at K=8,
  jitter cv 0.5, seed 1, on `econ_m133_b50_1x` (unfixed, then fixed binary)
  and on `level1_1x` (unfixed, then fixed), run with `--log-all-steps`.
  Sampled energy minima from those logs (every dispatched step plus one
  snapshot per 500 ticks): unfixed 81 / 80, fixed 60 / 60.

Per-tick logs, traces and metrics files stayed in the session scratchpad.
