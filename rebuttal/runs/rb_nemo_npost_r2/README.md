# rb_nemo_npost_r2

Authorization: the owner approved about 900 USD on 2026-11-13 for the ICLR 2027 rebuttal runs, including Claude Opus 5.5 as one added model; hard cap 900 USD across all batches.

Runner commit: bd14573f2e316ae005272d0b7a2896bc93afe82a (worktree rb-bd14). Simulator: archived paper binary thaw-sim-d39c71f491bf.
Delay pool: ~/Documents/scratch/thaw/.worktrees/iclr-rebuttal-runs/rebuttal/data/rb_pools/injected_latency_nemotron_npost.json, values_sha256 87e8ac34049588f16c88acd2edcc3ec38bf9660f1788cc1234f4cc3f886c9c66.
Registration: paper/data/registrations/rebuttal_2026_11_runs.txt.

Command:

    tools/experiments/run_level_matrix.py --out-dir ~/Documents/scratch/thaw/.worktrees/iclr-rebuttal-runs/rebuttal/runs/rb_nemo_npost_r2 --batch-id rb-nemo-npost-r2 --family latency --conditions terra_LATSTRESS_injected --seeds 201-210 --llm-workers 1 --llm-max-steps 3000 --max-spend-usd 35 --episode-cost-estimate-usd 2.7 --projection-abort-factor 6 --spend-ledger ~/Documents/scratch/thaw/.worktrees/iclr-rebuttal-runs/rebuttal/runs/rb_spend_nemo_npost_r2.jsonl --allow-prereg-divergence --allow-unpushed --llm-replay-rates 2 --llm-injected-latency-file ~/Documents/scratch/thaw/.worktrees/iclr-rebuttal-runs/rebuttal/data/rb_pools/injected_latency_nemotron_npost.json --llm-provider converse --llm-converse-model nvidia.nemotron-super-3-120b --llm-local-labels terra=nemotron,luna=nemotronb --llm-reasoning-effort low --llm-max-output-tokens 4096 --llm-summary-max-output-tokens 2000

Episodes:

- nemotron_LATSTRESS_injected seed 201 attempt 1: loss, survival 0.5371428571428571, cost 3.43 USD
- nemotron_LATSTRESS_injected seed 202 attempt 1: loss, survival 0.5791428571428572, cost 3.38 USD
- nemotron_LATSTRESS_injected seed 203 attempt 1: loss, survival 0.7285714285714285, cost 5.30 USD
- nemotron_LATSTRESS_injected seed 204 attempt 1: loss, survival 0.708, cost 4.39 USD
- nemotron_LATSTRESS_injected seed 205 attempt 1: loss, survival 0.42742857142857144, cost 2.77 USD
- nemotron_LATSTRESS_injected seed 206 attempt 1: loss, survival 0.6677142857142857, cost 4.27 USD
- nemotron_LATSTRESS_injected seed 207 attempt 1: loss, survival 0.5168571428571429, cost 3.46 USD
- nemotron_LATSTRESS_injected seed 208 attempt 1: loss, survival 0.5794285714285714, cost 3.76 USD

Spend: 30.77 USD settled (cap 35 USD); cap hit: True; completed: False.
Ledger: rebuttal/runs/rb_spend_nemo_npost_r2.jsonl. Traces and logs are not tracked (see the run archive).
