# rb_terra_u750

Authorization: the owner approved about 900 USD on 2026-11-13 for the ICLR 2027 rebuttal runs, including Claude Opus 5.5 as one added model; hard cap 900 USD across all batches.

Runner commit: 9ade1b7b9f71be888a4cc0e9d5a9245f3acc2efc (worktree rb-9ade). Simulator: archived paper binary thaw-sim-d39c71f491bf.
Delay pool: ~/Documents/scratch/thaw/.worktrees/iclr-rebuttal-runs/rebuttal/data/rb_pools/injected_latency_terra_u750.json, values_sha256 edeb864ab5f534d7e90a698b25bce168be631fcefb28d0567ddd9162f1d29df7.
Registration: paper/data/registrations/rebuttal_2026_11_runs.txt.

Command:

    tools/experiments/run_level_matrix.py --out-dir ~/Documents/scratch/thaw/.worktrees/iclr-rebuttal-runs/rebuttal/runs/rb_terra_u750 --batch-id rb-terra-u750 --family latency --conditions terra_LATSTRESS_injected --seeds 201-210 --llm-workers 1 --llm-max-steps 3000 --max-spend-usd 100 --episode-cost-estimate-usd 7 --projection-abort-factor 6 --spend-ledger ~/Documents/scratch/thaw/.worktrees/iclr-rebuttal-runs/rebuttal/runs/rb_spend_terra_u750.jsonl --allow-prereg-divergence --allow-unpushed --llm-replay-rates 8 --llm-injected-latency-file ~/Documents/scratch/thaw/.worktrees/iclr-rebuttal-runs/rebuttal/data/rb_pools/injected_latency_terra_u750.json --llm-provider mantle

Episodes:

- terra_LATSTRESS_injected seed 201 attempt 1: win, survival 1.0, cost 9.42 USD
- terra_LATSTRESS_injected seed 202 attempt 1: win, survival 1.0, cost 9.46 USD
- terra_LATSTRESS_injected seed 203 attempt 1: win, survival 1.0, cost 9.56 USD
- terra_LATSTRESS_injected seed 204 attempt 1: win, survival 1.0, cost 9.34 USD
- terra_LATSTRESS_injected seed 205 attempt 1: win, survival 1.0, cost 9.47 USD
- terra_LATSTRESS_injected seed 206 attempt 1: win, survival 1.0, cost 9.54 USD
- terra_LATSTRESS_injected seed 207 attempt 1: win, survival 1.0, cost 9.48 USD
- terra_LATSTRESS_injected seed 208 attempt 1: win, survival 1.0, cost 9.51 USD
- terra_LATSTRESS_injected seed 209 attempt 1: win, survival 1.0, cost 9.54 USD
- terra_LATSTRESS_injected seed 210 attempt 1: win, survival 1.0, cost 9.36 USD

Spend: 94.68 USD settled (cap 100 USD); cap hit: False; completed: True.
Ledger: rebuttal/runs/rb_spend_terra_u750.jsonl. Traces and logs are not tracked (see the run archive).
