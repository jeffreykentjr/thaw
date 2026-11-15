# rb_terra_inj2_fill

Authorization: the owner approved about 900 USD on 2026-11-13 for the ICLR 2027 rebuttal runs, including Claude Opus 5.5 as one added model; hard cap 900 USD across all batches.

Runner commit: 9ade1b7b9f71be888a4cc0e9d5a9245f3acc2efc (worktree rb-9ade). Simulator: archived paper binary thaw-sim-d39c71f491bf.
Delay pool: ~/Documents/scratch/thaw/.worktrees/iclr-rebuttal-runs/rebuttal/data/injected_latency_terra_LATSTRESS_8hz.json, values_sha256 2bcd4d3fd3bc1cbbb25e8e8ef0db97b96e0ee03be554609bbbe16c4ea2fa082c.
Registration: paper/data/registrations/rebuttal_2026_11_runs.txt.

Command:

    tools/experiments/run_level_matrix.py --out-dir ~/Documents/scratch/thaw/.worktrees/iclr-rebuttal-runs/rebuttal/runs/rb_terra_inj2_fill --batch-id rb-terra-inj2-fill --family latency --conditions terra_LATSTRESS_injected --seeds 203-205 --llm-workers 1 --llm-max-steps 3000 --max-spend-usd 70 --episode-cost-estimate-usd 18 --projection-abort-factor 6 --spend-ledger ~/Documents/scratch/thaw/.worktrees/iclr-rebuttal-runs/rebuttal/runs/rb_spend_terra_inj2_fill.jsonl --allow-prereg-divergence --allow-unpushed --llm-replay-rates 2 --llm-injected-latency-file ~/Documents/scratch/thaw/.worktrees/iclr-rebuttal-runs/rebuttal/data/injected_latency_terra_LATSTRESS_8hz.json --llm-provider mantle

Episodes:

- terra_LATSTRESS_injected seed 203 attempt 1: win, survival 1.0, cost 17.60 USD
- terra_LATSTRESS_injected seed 204 attempt 1: win, survival 1.0, cost 17.80 USD
- terra_LATSTRESS_injected seed 205 attempt 1: win, survival 1.0, cost 18.31 USD

Spend: 53.70 USD settled (cap 70 USD); cap hit: False; completed: True.
Ledger: rebuttal/runs/rb_spend_terra_inj2_fill.jsonl. Traces and logs are not tracked (see the run archive).
