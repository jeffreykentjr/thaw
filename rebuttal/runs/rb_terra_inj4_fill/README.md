# rb_terra_inj4_fill

Authorization: the owner approved about 900 USD on 2026-11-13 for the ICLR 2027 rebuttal runs, including Claude Opus 5.5 as one added model; hard cap 900 USD across all batches.

Runner commit: 9ade1b7b9f71be888a4cc0e9d5a9245f3acc2efc (worktree rb-9ade). Simulator: archived paper binary thaw-sim-d39c71f491bf.
Delay pool: ~/Documents/scratch/thaw/.worktrees/iclr-rebuttal-runs/rebuttal/data/injected_latency_terra_LATSTRESS_8hz.json, values_sha256 2bcd4d3fd3bc1cbbb25e8e8ef0db97b96e0ee03be554609bbbe16c4ea2fa082c.
Registration: paper/data/registrations/rebuttal_2026_11_runs.txt.

Command:

    tools/experiments/run_level_matrix.py --out-dir ~/Documents/scratch/thaw/.worktrees/iclr-rebuttal-runs/rebuttal/runs/rb_terra_inj4_fill --batch-id rb-terra-inj4-fill --family latency --conditions terra_LATSTRESS_injected --seeds 206-210 --llm-workers 1 --llm-max-steps 3000 --max-spend-usd 60 --episode-cost-estimate-usd 9.3 --projection-abort-factor 6 --spend-ledger ~/Documents/scratch/thaw/.worktrees/iclr-rebuttal-runs/rebuttal/runs/rb_spend_terra_inj4_fill.jsonl --allow-prereg-divergence --allow-unpushed --llm-replay-rates 4 --llm-injected-latency-file ~/Documents/scratch/thaw/.worktrees/iclr-rebuttal-runs/rebuttal/data/injected_latency_terra_LATSTRESS_8hz.json --llm-provider mantle

Episodes:

- terra_LATSTRESS_injected seed 206 attempt 1: win, survival 1.0, cost 9.28 USD
- terra_LATSTRESS_injected seed 207 attempt 1: win, survival 1.0, cost 9.13 USD
- terra_LATSTRESS_injected seed 208 attempt 1: win, survival 1.0, cost 9.33 USD
- terra_LATSTRESS_injected seed 209 attempt 1: win, survival 1.0, cost 9.24 USD
- terra_LATSTRESS_injected seed 210 attempt 1: win, survival 1.0, cost 9.09 USD

Spend: 46.06 USD settled (cap 60 USD); cap hit: False; completed: True.
Ledger: rebuttal/runs/rb_spend_terra_inj4_fill.jsonl. Traces and logs are not tracked (see the run archive).
