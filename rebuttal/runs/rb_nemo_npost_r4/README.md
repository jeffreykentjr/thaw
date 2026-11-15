# rb_nemo_npost_r4

Authorization: the owner approved about 900 USD on 2026-11-13 for the ICLR 2027 rebuttal runs, including Claude Opus 5.5 as one added model; hard cap 900 USD across all batches.

Runner commit: bd14573f2e316ae005272d0b7a2896bc93afe82a (worktree rb-bd14). Simulator: archived paper binary thaw-sim-d39c71f491bf.
Delay pool: ~/Documents/scratch/thaw/.worktrees/iclr-rebuttal-runs/rebuttal/data/rb_pools/injected_latency_nemotron_npost.json, values_sha256 87e8ac34049588f16c88acd2edcc3ec38bf9660f1788cc1234f4cc3f886c9c66.
Registration: paper/data/registrations/rebuttal_2026_11_runs.txt.

Command:

    tools/experiments/run_level_matrix.py --out-dir ~/Documents/scratch/thaw/.worktrees/iclr-rebuttal-runs/rebuttal/runs/rb_nemo_npost_r4 --batch-id rb-nemo-npost-r4 --family latency --conditions terra_LATSTRESS_injected --seeds 201-210 --llm-workers 1 --llm-max-steps 3000 --max-spend-usd 15 --episode-cost-estimate-usd 1.0 --projection-abort-factor 6 --spend-ledger ~/Documents/scratch/thaw/.worktrees/iclr-rebuttal-runs/rebuttal/runs/rb_spend_nemo_npost_r4.jsonl --allow-prereg-divergence --allow-unpushed --llm-replay-rates 4 --llm-injected-latency-file ~/Documents/scratch/thaw/.worktrees/iclr-rebuttal-runs/rebuttal/data/rb_pools/injected_latency_nemotron_npost.json --llm-provider converse --llm-converse-model nvidia.nemotron-super-3-120b --llm-local-labels terra=nemotron,luna=nemotronb --llm-reasoning-effort low --llm-max-output-tokens 4096 --llm-summary-max-output-tokens 2000

Episodes:

- nemotron_LATSTRESS_injected seed 201 attempt 1: loss, survival 0.38371428571428573, cost 1.16 USD
- nemotron_LATSTRESS_injected seed 202 attempt 1: loss, survival 0.39057142857142857, cost 1.13 USD
- nemotron_LATSTRESS_injected seed 203 attempt 1: loss, survival 0.5134285714285715, cost 1.61 USD
- nemotron_LATSTRESS_injected seed 204 attempt 1: loss, survival 0.4074285714285714, cost 1.03 USD
- nemotron_LATSTRESS_injected seed 205 attempt 1: loss, survival 0.44142857142857145, cost 1.44 USD
- nemotron_LATSTRESS_injected seed 206 attempt 1: loss, survival 0.43485714285714283, cost 1.42 USD
- nemotron_LATSTRESS_injected seed 207 attempt 1: loss, survival 0.41485714285714287, cost 1.28 USD
- nemotron_LATSTRESS_injected seed 208 attempt 1: loss, survival 0.36142857142857143, cost 0.95 USD
- nemotron_LATSTRESS_injected seed 209 attempt 1: loss, survival 0.4277142857142857, cost 1.44 USD
- nemotron_LATSTRESS_injected seed 210 attempt 1: loss, survival 0.49714285714285716, cost 1.48 USD

Spend: 12.92 USD settled (cap 15 USD); cap hit: False; completed: True.
Ledger: rebuttal/runs/rb_spend_nemo_npost_r4.jsonl. Traces and logs are not tracked (see the run archive).
