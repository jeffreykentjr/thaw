# Archived docs

These docs describe earlier stages of Thaw. Read them for history, not for how
things work now. The current docs are indexed in `docs/README.md`.

## Eras

1. **March 2026, spec build-out.** The full game: fauna, corruption, messaging,
   disasters, building and three game modes.
2. **April to May 2026, OpenReward and RL.** A hosted tool-calling environment on
   OpenReward, Tinker RL training, the feasibility analyzer and the DP scheduler.
   The RL line was cut.
3. **NeurIPS 2026 submission.** Withdrawn on 2026-08-02.
4. **August 2026, rescue and remediation.** Instrument fixes, rescue sweeps,
   the remediation audit, then the 08-27 reset to a holdable Level 0.
5. **Late August to September 2026, phases 1 to 3 and the ICLR rewrite.** The
   phase campaigns were retired by the timing correction.
6. **From 2026-09-23, the reboot.** `docs/reboot/MANIFESTO.md`.
7. **October to November 2026, viewer production.** The playable viewer, its
   review rounds and an early plan for hosted play.

## In this directory

### `2026-04-feasibility/`

- `playability-report.md`, `playability-report.json`: static feasibility report
  over the April configs, most of which are now in `episodes/old/`.
- `config_feasibility_summary.md`: `tools/config_feasibility.py` output over the
  April config set.
- `demand_test_summary.md`: heuristic and DP results on the April
  `*_demand.toml` configs.

### `2026-04-rl/`

- `rl_training_debug_findings.md`: Tinker PPO training debug notes.

### `2026-05-latency-sweep/`

- The K-tick action-interval sweep on `route_phased` and
  `route_interconnected`, with its plots and CSV. `tools/run_latency_sweep.py`
  reproduces it.

### `2026-09-pre-reboot/`

- `root_readme.md`: the root README at the ICLR freeze, with the OpenReward
  quick start, the Tinker and baseline tables, the feasibility tooling and the
  cloud VM notes that the reboot rewrite dropped.
