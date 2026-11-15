# rb_nemo_u750

Authorization: the owner approved about 900 USD on 2026-11-13 for the ICLR 2027 rebuttal runs, including Claude Opus 5.5 as one added model; hard cap 900 USD across all batches.

Runner commit: bd14573f2e316ae005272d0b7a2896bc93afe82a (worktree rb-bd14). Simulator: archived paper binary thaw-sim-d39c71f491bf.
Delay pool: ~/Documents/scratch/thaw/.worktrees/iclr-rebuttal-runs/rebuttal/data/rb_pools/injected_latency_nemotron_u750.json, values_sha256 edeb864ab5f534d7e90a698b25bce168be631fcefb28d0567ddd9162f1d29df7.
Registration: paper/data/registrations/rebuttal_2026_11_runs.txt.

Command:

    tools/experiments/run_level_matrix.py --out-dir ~/Documents/scratch/thaw/.worktrees/iclr-rebuttal-runs/rebuttal/runs/rb_nemo_u750 --batch-id rb-nemo-u750 --family latency --conditions terra_LATSTRESS_injected --seeds 201-210 --llm-workers 1 --llm-max-steps 3000 --max-spend-usd 30 --episode-cost-estimate-usd 2 --projection-abort-factor 6 --spend-ledger ~/Documents/scratch/thaw/.worktrees/iclr-rebuttal-runs/rebuttal/runs/rb_spend_nemo_u750.jsonl --allow-prereg-divergence --allow-unpushed --llm-replay-rates 8 --llm-injected-latency-file ~/Documents/scratch/thaw/.worktrees/iclr-rebuttal-runs/rebuttal/data/rb_pools/injected_latency_nemotron_u750.json --llm-provider converse --llm-converse-model nvidia.nemotron-super-3-120b --llm-local-labels terra=nemotron,luna=nemotronb --llm-reasoning-effort low --llm-max-output-tokens 4096 --llm-summary-max-output-tokens 2000

Episodes:

- nemotron_LATSTRESS_injected seed 201 attempt 1: loss, survival 0.5025714285714286, cost 2.66 USD
- nemotron_LATSTRESS_injected seed 202 attempt 1: loss, survival 0.5237142857142857, cost 2.79 USD
- nemotron_LATSTRESS_injected seed 203 attempt 1: loss, survival 0.45914285714285713, cost 2.43 USD
- nemotron_LATSTRESS_injected seed 204 attempt 1: loss, survival 0.5645714285714286, cost 2.86 USD
- nemotron_LATSTRESS_injected seed 205 attempt 1: loss, survival 0.5388571428571428, cost 2.96 USD
- nemotron_LATSTRESS_injected seed 206 attempt 1: loss, survival 0.5231428571428571, cost 2.96 USD
- nemotron_LATSTRESS_injected seed 207 attempt 1: loss, survival 0.564, cost 2.85 USD
- nemotron_LATSTRESS_injected seed 208 attempt 1: loss, survival 0.4402857142857143, cost 2.19 USD
- nemotron_LATSTRESS_injected seed 209 attempt 1: loss, survival 0.40914285714285714, cost 2.16 USD
- nemotron_LATSTRESS_injected seed 210 attempt 1: loss, survival 0.56, cost 3.12 USD

Spend: 26.99 USD settled (cap 30 USD); cap hit: False; completed: True.
Ledger: rebuttal/runs/rb_spend_nemo_u750.jsonl. Traces and logs are not tracked (see the run archive).
