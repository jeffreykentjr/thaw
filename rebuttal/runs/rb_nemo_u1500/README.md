# rb_nemo_u1500

Authorization: the owner approved about 900 USD on 2026-11-13 for the ICLR 2027 rebuttal runs, including Claude Opus 5.5 as one added model; hard cap 900 USD across all batches.

Runner commit: bd14573f2e316ae005272d0b7a2896bc93afe82a (worktree rb-bd14). Simulator: archived paper binary thaw-sim-d39c71f491bf.
Delay pool: ~/Documents/scratch/thaw/.worktrees/iclr-rebuttal-runs/rebuttal/data/rb_pools/injected_latency_nemotron_u1500.json, values_sha256 456558fbd1b37928ddfc4e4b2d022910cefec93744a95ace4d828f0026baab9b.
Registration: paper/data/registrations/rebuttal_2026_11_runs.txt.

Command:

    tools/experiments/run_level_matrix.py --out-dir ~/Documents/scratch/thaw/.worktrees/iclr-rebuttal-runs/rebuttal/runs/rb_nemo_u1500 --batch-id rb-nemo-u1500 --family latency --conditions terra_LATSTRESS_injected --seeds 201-210 --llm-workers 1 --llm-max-steps 3000 --max-spend-usd 30 --episode-cost-estimate-usd 2 --projection-abort-factor 6 --spend-ledger ~/Documents/scratch/thaw/.worktrees/iclr-rebuttal-runs/rebuttal/runs/rb_spend_nemo_u1500.jsonl --allow-prereg-divergence --allow-unpushed --llm-replay-rates 8 --llm-injected-latency-file ~/Documents/scratch/thaw/.worktrees/iclr-rebuttal-runs/rebuttal/data/rb_pools/injected_latency_nemotron_u1500.json --llm-provider converse --llm-converse-model nvidia.nemotron-super-3-120b --llm-local-labels terra=nemotron,luna=nemotronb --llm-reasoning-effort low --llm-max-output-tokens 4096 --llm-summary-max-output-tokens 2000

Episodes:

- nemotron_LATSTRESS_injected seed 201 attempt 1: loss, survival 0.4005714285714286, cost 0.95 USD
- nemotron_LATSTRESS_injected seed 202 attempt 1: loss, survival 0.4634285714285714, cost 1.16 USD
- nemotron_LATSTRESS_injected seed 203 attempt 1: loss, survival 0.46485714285714286, cost 1.26 USD
- nemotron_LATSTRESS_injected seed 204 attempt 1: loss, survival 0.30857142857142855, cost 0.76 USD
- nemotron_LATSTRESS_injected seed 205 attempt 1: loss, survival 0.3537142857142857, cost 0.81 USD
- nemotron_LATSTRESS_injected seed 206 attempt 1: loss, survival 0.3534285714285714, cost 0.82 USD
- nemotron_LATSTRESS_injected seed 207 attempt 1: loss, survival 0.3037142857142857, cost 0.57 USD
- nemotron_LATSTRESS_injected seed 208 attempt 1: loss, survival 0.39171428571428574, cost 0.90 USD
- nemotron_LATSTRESS_injected seed 209 attempt 1: loss, survival 0.3822857142857143, cost 0.90 USD
- nemotron_LATSTRESS_injected seed 210 attempt 1: loss, survival 0.3934285714285714, cost 0.93 USD

Spend: 9.05 USD settled (cap 30 USD); cap hit: False; completed: True.
Ledger: rebuttal/runs/rb_spend_nemo_u1500.jsonl. Traces and logs are not tracked (see the run archive).
