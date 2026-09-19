# Regression replay of the committed scripted evidence

Purpose: show that the committed scripted rows in
`rebuttal/runs/corrected_phase12_1x_v1/scripted/summary.jsonl` reproduce on the
current simulator binary, so they can serve as the reference curve for a new
difficulty level. Five cells (four heuristic, one exhaustive DP replay) were
rerun for seeds 1 to 10 through the campaign runner and compared row by row.

Verdict: all 50 replayed rows match the committed rows exactly on
survival_ticks, survival_fraction, outcome, realized_mean_gap and
realized_dispatch_count (and, as a bonus check, realized_cv). The sim is
deterministic per seed across a different platform, build profile and two
intervening sim commits. No mismatch investigation was needed.

## Provenance

| | committed reference | this replay |
|---|---|---|
| batch_id | corrected-phase12-scripted-1x-v1 | audit-regression-v1 |
| created | 2026-08-29T10:47:21Z | 2026-09-04T12:01:57Z |
| git commit | ce4f56241f1a8505f01f04e064794a7c5376a3d4 | 6e41b03044da3c145f928e31477829d7e3e74c75 |
| platform | macOS-26.5-arm64 | Linux-7.1.5-100.fc43.x86_64 |
| python | 3.12.14 | 3.14.6 |
| simulator_path | ~/code/thaw-alt/target/debug/thaw-sim | ~/tg-inertia/release/thaw-sim |
| build profile | debug | release |
| simulator_sha256 | c803540a7f309515514c06cb9d6e2dbc9436493b447d043ceabbfdb780479b8e | a7b5e3514d56cc879be7e5ca12a1412990a777bcf6c09220b5a43006481f72fd |
| tick_compression | 2.0 | 2.0 |
| summary schema | 3 | 8 |
| scripted workers | 8 | 8 |
| max_attempts | 1 | 1 |

Source for both columns: `manifest.json` in each run directory (`runtime` and
`git` sections).

Sim-affecting commits between the two provenance commits
(`git log ce4f5624..6e41b030 -- thaw-sim thaw-protocol`):

- c948bd9c "Flush the sim metrics log after every record": `thaw-sim/src/scoring/mod.rs`
  and `thaw-sim/src/systems/output.rs`; the metrics writer flushes per record
  instead of at episode end. No effect on the trajectory.
- e1496537 "Fix LLM core-mechanics guidance and resource grounding (#285)":
  `thaw-sim/src/systems/simulation.rs` factors the processing yield into
  `processed_yield_amount`, whose `round().max(1.0) as u32` is equal to the
  previous `round() as u32` followed by `max(1)` for every non-negative input;
  `thaw-sim/src/systems/output.rs` and `thaw-protocol/src/wire.rs` add
  observation fields. No effect on the trajectory, confirmed below.

## Command

```
THAW_SIM_BINARY=~/tg-inertia/release/thaw-sim \
  .venv/bin/python tools/experiments/run_level_matrix.py \
  --out-dir rebuttal/runs/audit_regression_v1 \
  --batch-id audit-regression-v1 --family 1x \
  --conditions heuristic_L1_k8,heuristic_L1_k32,heuristic_L1_k48,heuristic_L0_k48,dp_replay_L1_k1 \
  --seeds 1-10 --max-attempts 1 --scripted-workers 8 --allow-unpushed
```

`--plan-only` was run first (5 cells, 50 scripted episodes, 0 LLM episodes,
spend cap none). The real run exited 0; `run_status.json` records
`completed: true`, `cap_hit: false`, `cumulative_spend_usd: 0.0`. Campaign wall
clock: 13:01:57 to 13:12:40 BST, 643 s, with two other 8-worker sweeps sharing
the 32-core machine. Every row has `attempt: 1`, `infra_excluded: false`,
`censored: false`, `termination_class: terminal`, `plan_divergence: false`.

## Row comparison against the committed rows

Committed rows: the 50 rows of
`rebuttal/runs/corrected_phase12_1x_v1/scripted/summary.jsonl` with the same
(condition_id, seed). Comparison is exact equality on the raw JSON values
(floats compared bit-for-bit, no tolerance).

Fields compared: survival_ticks, survival_fraction, outcome, realized_mean_gap,
realized_dispatch_count.

| cell | seeds compared | exact-match rows | mismatching rows | fields mismatching |
|---|---|---|---|---|
| heuristic_L1_k8 | 10 | 10 | 0 | none |
| heuristic_L1_k32 | 10 | 10 | 0 | none |
| heuristic_L1_k48 | 10 | 10 | 0 | none |
| heuristic_L0_k48 | 10 | 10 | 0 | none |
| dp_replay_L1_k1 | 10 | 10 | 0 | none |
| all | 50 | 50 | 0 | |

Mismatches: none. Every compared field is identical in all 50 rows.

Additional exact matches, not required but checked: realized_cv 50 of 50.

Per-cell outcome summary of the replayed rows (identical to the committed
rows):

| cell | wins | survival_ticks (seeds 1 to 10) |
|---|---|---|
| heuristic_L1_k8 | 10/10 | 18000 x 10 |
| heuristic_L1_k32 | 3/10 | 17385, 18000, 17886, 18000, 17511, 17591, 16010, 17635, 17760, 18000 |
| heuristic_L1_k48 | 0/10 | 13932, 14391, 12383, 12381, 10130, 13133, 12382, 12381, 13757, 12382 |
| heuristic_L0_k48 | 8/10 | 18000, 18000, 18000, 18000, 16122, 17586, 18000, 18000, 18000, 18000 |
| dp_replay_L1_k1 | 10/10 | 18000 x 10 |

Because everything matched, the step-3 diagnostics (rerun for determinism on
the current binary, debug-profile rerun) were not run. The sha256 of the
committed binary does differ from the current one (different commit, platform
and profile, see the provenance table), and that difference had no effect on
any row.

## Deposits (schema 8 columns, heuristic cells)

The committed schema-3 rows have no deposit columns. The replayed schema-8 rows
carry them; the source is the per-episode sim metrics log, summarised by
`tools/experiments/episode_metrics.py` into the summary row.

| cell | seed | survival_ticks | deposits_by_2000 | deposits_by_4000 | deposits_by_8000 | deposits_total |
|---|---|---|---|---|---|---|
| heuristic_L1_k8 | 1 | 18000 | 16 | 40 | 80 | 182 |
| heuristic_L1_k8 | 2 | 18000 | 16 | 40 | 79 | 181 |
| heuristic_L1_k8 | 3 | 18000 | 16 | 40 | 80 | 178 |
| heuristic_L1_k8 | 4 | 18000 | 16 | 40 | 79 | 190 |
| heuristic_L1_k8 | 5 | 18000 | 16 | 40 | 82 | 186 |
| heuristic_L1_k8 | 6 | 18000 | 16 | 40 | 77 | 181 |
| heuristic_L1_k8 | 7 | 18000 | 16 | 40 | 79 | 184 |
| heuristic_L1_k8 | 8 | 18000 | 16 | 40 | 80 | 179 |
| heuristic_L1_k8 | 9 | 18000 | 16 | 40 | 78 | 178 |
| heuristic_L1_k8 | 10 | 18000 | 16 | 40 | 76 | 184 |
| heuristic_L1_k32 | 1 | 17385 | 8 | 24 | 48 | 104 |
| heuristic_L1_k32 | 2 | 18000 | 12 | 24 | 48 | 113 |
| heuristic_L1_k32 | 3 | 17886 | 8 | 24 | 48 | 111 |
| heuristic_L1_k32 | 4 | 18000 | 11 | 24 | 48 | 113 |
| heuristic_L1_k32 | 5 | 17511 | 8 | 22 | 46 | 108 |
| heuristic_L1_k32 | 6 | 17591 | 9 | 23 | 48 | 111 |
| heuristic_L1_k32 | 7 | 16010 | 8 | 24 | 48 | 96 |
| heuristic_L1_k32 | 8 | 17635 | 8 | 23 | 48 | 111 |
| heuristic_L1_k32 | 9 | 17760 | 9 | 23 | 48 | 110 |
| heuristic_L1_k32 | 10 | 18000 | 8 | 24 | 48 | 114 |
| heuristic_L1_k48 | 1 | 13932 | 8 | 17 | 38 | 65 |
| heuristic_L1_k48 | 2 | 14391 | 8 | 19 | 40 | 71 |
| heuristic_L1_k48 | 3 | 12383 | 8 | 16 | 38 | 56 |
| heuristic_L1_k48 | 4 | 12381 | 8 | 16 | 33 | 56 |
| heuristic_L1_k48 | 5 | 10130 | 8 | 16 | 32 | 40 |
| heuristic_L1_k48 | 6 | 13133 | 8 | 16 | 35 | 60 |
| heuristic_L1_k48 | 7 | 12382 | 8 | 16 | 36 | 56 |
| heuristic_L1_k48 | 8 | 12381 | 8 | 16 | 32 | 56 |
| heuristic_L1_k48 | 9 | 13757 | 8 | 16 | 38 | 66 |
| heuristic_L1_k48 | 10 | 12382 | 8 | 16 | 36 | 56 |
| heuristic_L0_k48 | 1 | 18000 | 8 | 17 | 38 | 85 |
| heuristic_L0_k48 | 2 | 18000 | 8 | 19 | 40 | 88 |
| heuristic_L0_k48 | 3 | 18000 | 8 | 16 | 36 | 85 |
| heuristic_L0_k48 | 4 | 18000 | 8 | 16 | 34 | 84 |
| heuristic_L0_k48 | 5 | 16122 | 8 | 16 | 32 | 72 |
| heuristic_L0_k48 | 6 | 17586 | 8 | 16 | 36 | 80 |
| heuristic_L0_k48 | 7 | 18000 | 8 | 16 | 35 | 84 |
| heuristic_L0_k48 | 8 | 18000 | 8 | 16 | 33 | 84 |
| heuristic_L0_k48 | 9 | 18000 | 8 | 16 | 37 | 86 |
| heuristic_L0_k48 | 10 | 18000 | 8 | 16 | 37 | 88 |

Per-cell means over seeds 1 to 10 (dp_replay included for reference; its ten
episodes are identical: 16, 32, 52, 108 deposits and 378 steps on every seed):

| cell | mean deposits_by_2000 | mean deposits_by_4000 | mean deposits_by_8000 | mean deposits_total | wins |
|---|---|---|---|---|---|
| heuristic_L1_k8 | 16.0 | 40.0 | 79.0 | 182.3 | 10/10 |
| heuristic_L1_k32 | 8.9 | 23.5 | 47.8 | 109.1 | 3/10 |
| heuristic_L1_k48 | 8.0 | 16.4 | 35.8 | 58.2 | 0/10 |
| heuristic_L0_k48 | 8.0 | 16.4 | 35.8 | 83.6 | 8/10 |
| dp_replay_L1_k1 | 16.0 | 32.0 | 52.0 | 108.0 | 10/10 |

## Per-episode wall seconds

`wall_seconds` from each summary row. Committed: macOS arm64 debug binary,
8 workers. Replay: Linux x86_64 release binary, 8 workers, with two other
8-worker sweeps sharing the 32-core machine. Wall time is dominated by the
per-tick ZMQ round trip, not sim compute, so the release build is only 10 to 25
percent faster on the heuristic cells and indistinguishable on dp_replay.

| cell | seed | committed wall_s | replay wall_s | ratio |
|---|---|---|---|---|
| heuristic_L1_k8 | 1 | 33.7 | 30.8 | 0.91 |
| heuristic_L1_k8 | 2 | 34.1 | 30.7 | 0.90 |
| heuristic_L1_k8 | 3 | 33.7 | 30.2 | 0.90 |
| heuristic_L1_k8 | 4 | 34.9 | 30.2 | 0.87 |
| heuristic_L1_k8 | 5 | 33.6 | 31.9 | 0.95 |
| heuristic_L1_k8 | 6 | 33.3 | 30.9 | 0.93 |
| heuristic_L1_k8 | 7 | 33.7 | 27.1 | 0.80 |
| heuristic_L1_k8 | 8 | 33.7 | 26.8 | 0.80 |
| heuristic_L1_k8 | 9 | 34.4 | 27.2 | 0.79 |
| heuristic_L1_k8 | 10 | 34.5 | 28.7 | 0.83 |
| heuristic_L1_k32 | 1 | 27.2 | 22.8 | 0.84 |
| heuristic_L1_k32 | 2 | 26.8 | 23.4 | 0.87 |
| heuristic_L1_k32 | 3 | 26.3 | 23.5 | 0.89 |
| heuristic_L1_k32 | 4 | 26.4 | 23.0 | 0.87 |
| heuristic_L1_k32 | 5 | 25.8 | 22.9 | 0.89 |
| heuristic_L1_k32 | 6 | 26.2 | 22.9 | 0.87 |
| heuristic_L1_k32 | 7 | 24.3 | 21.5 | 0.88 |
| heuristic_L1_k32 | 8 | 27.1 | 23.4 | 0.86 |
| heuristic_L1_k32 | 9 | 26.1 | 21.6 | 0.83 |
| heuristic_L1_k32 | 10 | 27.1 | 21.4 | 0.79 |
| heuristic_L1_k48 | 1 | 20.8 | 17.6 | 0.84 |
| heuristic_L1_k48 | 2 | 20.8 | 18.1 | 0.87 |
| heuristic_L1_k48 | 3 | 19.0 | 15.8 | 0.84 |
| heuristic_L1_k48 | 4 | 19.3 | 15.9 | 0.83 |
| heuristic_L1_k48 | 5 | 14.6 | 13.3 | 0.91 |
| heuristic_L1_k48 | 6 | 19.4 | 16.4 | 0.85 |
| heuristic_L1_k48 | 7 | 18.8 | 16.0 | 0.85 |
| heuristic_L1_k48 | 8 | 18.2 | 16.1 | 0.88 |
| heuristic_L1_k48 | 9 | 25.6 | 18.0 | 0.70 |
| heuristic_L1_k48 | 10 | 21.2 | 16.3 | 0.77 |
| heuristic_L0_k48 | 1 | 26.8 | 22.0 | 0.82 |
| heuristic_L0_k48 | 2 | 26.1 | 22.3 | 0.86 |
| heuristic_L0_k48 | 3 | 27.1 | 22.3 | 0.83 |
| heuristic_L0_k48 | 4 | 26.4 | 21.9 | 0.83 |
| heuristic_L0_k48 | 5 | 24.8 | 20.1 | 0.81 |
| heuristic_L0_k48 | 6 | 26.5 | 21.5 | 0.81 |
| heuristic_L0_k48 | 7 | 28.1 | 22.8 | 0.81 |
| heuristic_L0_k48 | 8 | 28.5 | 22.5 | 0.79 |
| heuristic_L0_k48 | 9 | 27.9 | 21.6 | 0.78 |
| heuristic_L0_k48 | 10 | 28.5 | 21.0 | 0.74 |
| dp_replay_L1_k1 | 1 | 66.9 | 65.5 | 0.98 |
| dp_replay_L1_k1 | 2 | 63.3 | 64.7 | 1.02 |
| dp_replay_L1_k1 | 3 | 59.7 | 65.8 | 1.10 |
| dp_replay_L1_k1 | 4 | 61.8 | 55.0 | 0.89 |
| dp_replay_L1_k1 | 5 | 63.0 | 60.2 | 0.95 |
| dp_replay_L1_k1 | 6 | 66.3 | 62.8 | 0.95 |
| dp_replay_L1_k1 | 7 | 66.4 | 65.7 | 0.99 |
| dp_replay_L1_k1 | 8 | 66.5 | 66.4 | 1.00 |
| dp_replay_L1_k1 | 9 | 66.3 | 66.2 | 1.00 |
| dp_replay_L1_k1 | 10 | 69.2 | 67.6 | 0.98 |

| cell | committed mean wall_s | replay mean wall_s | replay min | replay max |
|---|---|---|---|---|
| heuristic_L1_k8 | 34.0 | 29.4 | 26.8 | 31.9 |
| heuristic_L1_k32 | 26.3 | 22.6 | 21.4 | 23.5 |
| heuristic_L1_k48 | 19.8 | 16.3 | 13.3 | 18.1 |
| heuristic_L0_k48 | 27.1 | 21.8 | 20.1 | 22.8 |
| dp_replay_L1_k1 | 64.9 | 64.0 | 55.0 | 67.6 |

Sum of replay episode wall seconds: 1542 s over 50 episodes, 643 s campaign
wall clock at 8 workers.

## Files

Committed: `summary.jsonl` (50 schema-8 rows), `manifest.json` and
`manifests/`, `SHA256SUMS` (105 entries covering every file the runner wrote,
verified with `sha256sum -c` after the run), `run_status.json`, this README
and `.gitignore`.

Excluded by `.gitignore`: the per-cell `logs/` (2.9 MB for the run),
`metrics/` (1.2 to 2.2 MB per episode, 98 MB for the run) and `traces/`
(empty for scripted controllers). Their digests are in `SHA256SUMS`. The
README was written after the run and is therefore not in `SHA256SUMS`; the
`.gitignore` was placed before the run finished and is.
