# Archived docs

These docs describe earlier eras of Thaw. Each one opens with a banner that says
what replaced it. Read them for history, not for how things work now. The
current docs are indexed in `docs/README.md`.

## Eras

1. **March 2026, spec build-out.** The full game: fauna, corruption, messaging,
   disasters, building, three game modes, human play through byplay.
2. **April to May 2026, OpenReward and RL.** A hosted tool-calling environment on
   OpenReward, Tinker RL training, the feasibility analyzer and the DP scheduler.
   The RL line was cut.
3. **NeurIPS 2026 submission.** Withdrawn on 2026-08-02.
4. **August 2026, rescue and remediation.** Instrument fixes, rescue sweeps,
   the remediation audit, then the 08-27 reset to a holdable Level 0.
5. **Late August to September 2026, phases 1 to 3 and the ICLR rewrite.** The
   phase campaigns were retired by the timing correction. The ICLR 2027 paper
   rests on the retained batches. `docs/plan_of_record_iclr_2027.md` is its plan.
6. **From 2026-09-23, the reboot.** `docs/reboot/MANIFESTO.md`.

## In this directory

### `2026-04-feasibility/`

- `playability-report.md`, `playability-report.json`: static feasibility report
  over the April configs, most of which are now in `episodes/old/`.
- `config_feasibility_summary.md`: `tools/config_feasibility.py` output over the
  April config set.
- `demand_test_summary.md`: heuristic and DP results on the `*_demand.toml`
  configs (`episodes/demand/`).

### `2026-08-rescue/`

- `plan_workstream_C_bedrock.md`: the rescue's Bedrock run plan.
- `plan_workstream_D_paper.md`: the rescue's paper revision plan.
- `frontier_c_summary.md`: rescue LLM latency results on `route_phased`.
- `frontier_band_paused_v1_results.md`, `frontier_latency_injection_v1_results.md`:
  frontier band tables from the rescue.

### `2026-08-reset/`

- `soundness_batch_spec.md`: the soundness batch that preceded the Level 0
  campaign.

### `2026-09-pre-reboot/`

- `root_readme.md`: the root README at the ICLR freeze, with the OpenReward
  quick start, the Tinker and baseline tables, the feasibility tooling and the
  cloud VM notes that the reboot rewrite dropped.

## Historical docs kept at their old paths

These carry the same kind of banner but did not move, because code, tests or the
paper record link to their paths.

| path | era | why it stays |
|---|---|---|
| `docs/experiment_backlog.md` | April to August | the paper record and `campaigns/llm_baselines.toml` link to it |
| `docs/remediation_plan.md` | August rescue | the plan of record, `paper/CONTRIBUTING.md` and `tools/rebuttal/delta_report.py` link to it |
| `docs/delta_report.md` | August rescue | `tools/rebuttal/delta_report.py` writes it |
| `docs/rescue_summary.md` | August rescue | `docs/experiments/` links to it |
| `docs/rescue_red_team_findings.md` | August rescue | the plan of record links to it |
| `docs/judge_provenance_c5_results.md` | August rescue | the spend ledger and `rebuttal/README.md` link to it |
| `docs/frontier_band_v1_results.md` | August rescue | `tools/rebuttal/analyze_frontier_band.py` and `docs/experiments/` link to it |
| `docs/plan_workstream_B3_handoff.md` | August rescue | `tools/test_dp_replay.py` cites it |
| `docs/rl_training_debug_findings.md` | April RL | `tools/tinker/main.py` cites it |
| `docs/latency_ablation_sweep/` | May 2026 | `tools/run_latency_sweep.py` writes there |
| `openreward/README.md` | March to April | the OpenReward environment card; the package itself is still the Python harness |
| `scripts/README.md` | April RL | documents OpenReward sweep scripts that sit beside it |
| `tools/tinker/README.md` | April RL | documents the vendored Tinker trainer beside it |
