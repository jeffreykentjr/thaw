# rb_luna_c125

Authorization: the owner approved about 900 USD on 2026-11-13 for the ICLR 2027 rebuttal runs, including Claude Opus 5.5 as one added model; hard cap 900 USD across all batches.

Runner commit: 9ade1b7b9f71be888a4cc0e9d5a9245f3acc2efc (worktree rb-9ade). Simulator: archived paper binary thaw-sim-d39c71f491bf.
Delay pool: ~/Documents/scratch/thaw/.worktrees/iclr-rebuttal-runs/rebuttal/data/rb_pools/injected_latency_luna_c125.json, values_sha256 8fe603e7588af772994dd6190e82f02566e3babd67cc1f03d502603c6bfa272a.
Registration: paper/data/registrations/rebuttal_2026_11_runs.txt.

Command:

    tools/experiments/run_level_matrix.py --out-dir ~/Documents/scratch/thaw/.worktrees/iclr-rebuttal-runs/rebuttal/runs/rb_luna_c125 --batch-id rb-luna-c125 --family latency --conditions luna_LATSTRESS_injected --seeds 201-205 --llm-workers 1 --llm-max-steps 0 --max-spend-usd 30 --episode-cost-estimate-usd 4.5 --projection-abort-factor 6 --spend-ledger ~/Documents/scratch/thaw/.worktrees/iclr-rebuttal-runs/rebuttal/runs/rb_spend_luna_c125.jsonl --allow-prereg-divergence --allow-unpushed --llm-replay-rates 8 --llm-injected-latency-file ~/Documents/scratch/thaw/.worktrees/iclr-rebuttal-runs/rebuttal/data/rb_pools/injected_latency_luna_c125.json --llm-provider mantle

Episodes:

- luna_LATSTRESS_injected seed 201 attempt 1: win, survival 1.0, cost 4.98 USD
- luna_LATSTRESS_injected seed 202 attempt 1: win, survival 1.0, cost 5.13 USD
- luna_LATSTRESS_injected seed 203 attempt 1: win, survival 1.0, cost 5.17 USD
- luna_LATSTRESS_injected seed 204 attempt 1: win, survival 1.0, cost 4.88 USD
- luna_LATSTRESS_injected seed 205 attempt 1: win, survival 1.0, cost 4.98 USD

Spend: 25.15 USD settled (cap 30 USD); cap hit: False; completed: True.
Ledger: rebuttal/runs/rb_spend_luna_c125.jsonl. Traces and logs are not tracked (see the run archive).
