# rb_nemo_npost_r8

Authorization: the owner approved about 900 USD on 2026-11-13 for the ICLR 2027 rebuttal runs, including Claude Opus 5.5 as one added model; hard cap 900 USD across all batches.

Runner commit: bd14573f2e316ae005272d0b7a2896bc93afe82a (worktree rb-bd14). Simulator: archived paper binary thaw-sim-d39c71f491bf.
Delay pool: ~/Documents/scratch/thaw/.worktrees/iclr-rebuttal-runs/rebuttal/data/rb_pools/injected_latency_nemotron_npost.json, values_sha256 87e8ac34049588f16c88acd2edcc3ec38bf9660f1788cc1234f4cc3f886c9c66.
Registration: paper/data/registrations/rebuttal_2026_11_runs.txt.

Command:

    tools/experiments/run_level_matrix.py --out-dir ~/Documents/scratch/thaw/.worktrees/iclr-rebuttal-runs/rebuttal/runs/rb_nemo_npost_r8 --batch-id rb-nemo-npost-r8 --family latency --conditions terra_LATSTRESS_injected --seeds 201-210 --llm-workers 1 --llm-max-steps 3000 --max-spend-usd 10 --episode-cost-estimate-usd 0.4 --projection-abort-factor 6 --spend-ledger ~/Documents/scratch/thaw/.worktrees/iclr-rebuttal-runs/rebuttal/runs/rb_spend_nemo_npost_r8.jsonl --allow-prereg-divergence --allow-unpushed --llm-replay-rates 8 --llm-injected-latency-file ~/Documents/scratch/thaw/.worktrees/iclr-rebuttal-runs/rebuttal/data/rb_pools/injected_latency_nemotron_npost.json --llm-provider converse --llm-converse-model nvidia.nemotron-super-3-120b --llm-local-labels terra=nemotron,luna=nemotronb --llm-reasoning-effort low --llm-max-output-tokens 4096 --llm-summary-max-output-tokens 2000

Episodes:

- nemotron_LATSTRESS_injected seed 201 attempt 1: loss, survival 0.372, cost 0.51 USD
- nemotron_LATSTRESS_injected seed 202 attempt 1: loss, survival 0.3077142857142857, cost 0.33 USD
- nemotron_LATSTRESS_injected seed 203 attempt 1: loss, survival 0.3102857142857143, cost 0.41 USD
- nemotron_LATSTRESS_injected seed 204 attempt 1: loss, survival 0.318, cost 0.35 USD
- nemotron_LATSTRESS_injected seed 205 attempt 1: loss, survival 0.2977142857142857, cost 0.36 USD
- nemotron_LATSTRESS_injected seed 206 attempt 1: loss, survival 0.3414285714285714, cost 0.54 USD
- nemotron_LATSTRESS_injected seed 207 attempt 1: loss, survival 0.2985714285714286, cost 0.32 USD
- nemotron_LATSTRESS_injected seed 208 attempt 1: loss, survival 0.2977142857142857, cost 0.37 USD
- nemotron_LATSTRESS_injected seed 209 attempt 1: loss, survival 0.37, cost 0.60 USD
- nemotron_LATSTRESS_injected seed 210 attempt 1: loss, survival 0.352, cost 0.59 USD

Spend: 4.38 USD settled (cap 10 USD); cap hit: False; completed: True.
Ledger: rebuttal/runs/rb_spend_nemo_npost_r8.jsonl. Traces and logs are not tracked (see the run archive).
