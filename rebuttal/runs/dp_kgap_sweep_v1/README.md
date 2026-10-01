# dp_kgap_sweep_v1

Exploratory dp_replay cadence sweep: the exhaustive max-min schedules for
level0_1x and level1_1x executed under the global K-tick latency gate at
K in {8, 16, 24, 32, 48, 64, 96}, seeds 1-10, jitter cv 0.5,
divergence-policy report. 140 episodes, run at commit fa272d4.

- `summary.jsonl`: one RESULT_JSON row per episode with level/interval_k/seed keys.
- `manifest.json`: command template, schedule SHA-256s, grid, and environment.
- Full logs and per-tick metrics:
  `s3://thaw-experiment-logs-ACCOUNT_ID/thaw-experiments/exploratory/dp_kgap_sweep_v1/`

Interpretation and caveats: `docs/experiments/dp_kgap_sweep.md`. Not campaign
evidence (10 seeds per cell vs the campaign's 30); it measures the K>1 replay
estimand the corrected campaign summary left open.
