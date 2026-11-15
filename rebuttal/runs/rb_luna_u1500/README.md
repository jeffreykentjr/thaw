# rb_luna_u1500

Authorization: the owner approved about 900 USD on 2026-11-13 for the ICLR 2027 rebuttal runs, including Claude Opus 5.5 as one added model; hard cap 900 USD across all batches.

Runner commit: 9ade1b7b9f71be888a4cc0e9d5a9245f3acc2efc (worktree rb-9ade). Simulator: archived paper binary thaw-sim-d39c71f491bf.
Delay pool: ~/Documents/scratch/thaw/.worktrees/iclr-rebuttal-runs/rebuttal/data/rb_pools/injected_latency_luna_u1500.json, values_sha256 456558fbd1b37928ddfc4e4b2d022910cefec93744a95ace4d828f0026baab9b.
Registration: paper/data/registrations/rebuttal_2026_11_runs.txt.

Command:

    tools/experiments/run_level_matrix.py --out-dir ~/Documents/scratch/thaw/.worktrees/iclr-rebuttal-runs/rebuttal/runs/rb_luna_u1500 --batch-id rb-luna-u1500 --family latency --conditions luna_LATSTRESS_injected --seeds 201-210 --llm-workers 1 --llm-max-steps 3000 --max-spend-usd 15 --episode-cost-estimate-usd 1 --projection-abort-factor 6 --spend-ledger ~/Documents/scratch/thaw/.worktrees/iclr-rebuttal-runs/rebuttal/runs/rb_spend_luna_u1500.jsonl --allow-prereg-divergence --allow-unpushed --llm-replay-rates 8 --llm-injected-latency-file ~/Documents/scratch/thaw/.worktrees/iclr-rebuttal-runs/rebuttal/data/rb_pools/injected_latency_luna_u1500.json --llm-provider mantle

Episodes:

- luna_LATSTRESS_injected seed 201 attempt 1: loss, survival 0.4522857142857143, cost 0.20 USD
- luna_LATSTRESS_injected seed 202 attempt 1: loss, survival 0.6168571428571429, cost 0.31 USD
- luna_LATSTRESS_injected seed 203 attempt 1: loss, survival 0.6328571428571429, cost 0.32 USD
- luna_LATSTRESS_injected seed 204 attempt 1: loss, survival 0.4382857142857143, cost 0.20 USD
- luna_LATSTRESS_injected seed 205 attempt 1: loss, survival 0.42714285714285716, cost 0.19 USD
- luna_LATSTRESS_injected seed 206 attempt 1: loss, survival 0.6982857142857143, cost 0.33 USD
- luna_LATSTRESS_injected seed 207 attempt 1: loss, survival 0.5188571428571429, cost 0.24 USD
- luna_LATSTRESS_injected seed 208 attempt 1: loss, survival 0.4342857142857143, cost 0.19 USD
- luna_LATSTRESS_injected seed 209 attempt 1: loss, survival 0.498, cost 0.23 USD
- luna_LATSTRESS_injected seed 210 attempt 1: loss, survival 0.4868571428571429, cost 0.22 USD

Spend: 2.42 USD settled (cap 15 USD); cap hit: False; completed: True.
Ledger: rebuttal/runs/rb_spend_luna_u1500.jsonl. Traces and logs are not tracked (see the run archive).
