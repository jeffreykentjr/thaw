# rb_nemo_c125

Authorization: the owner approved about 900 USD on 2026-11-13 for the ICLR 2027 rebuttal runs, including Claude Opus 5.5 as one added model; hard cap 900 USD across all batches.

Runner commit: bd14573f2e316ae005272d0b7a2896bc93afe82a (worktree rb-bd14). Simulator: archived paper binary thaw-sim-d39c71f491bf.
Delay pool: ~/Documents/scratch/thaw/.worktrees/iclr-rebuttal-runs/rebuttal/data/rb_pools/injected_latency_nemotron_c125.json, values_sha256 8fe603e7588af772994dd6190e82f02566e3babd67cc1f03d502603c6bfa272a.
Registration: paper/data/registrations/rebuttal_2026_11_runs.txt.

Command:

    tools/experiments/run_level_matrix.py --out-dir ~/Documents/scratch/thaw/.worktrees/iclr-rebuttal-runs/rebuttal/runs/rb_nemo_c125 --batch-id rb-nemo-c125 --family latency --conditions terra_LATSTRESS_injected --seeds 201-205 --llm-workers 1 --llm-max-steps 0 --max-spend-usd 110 --episode-cost-estimate-usd 18 --projection-abort-factor 6 --spend-ledger ~/Documents/scratch/thaw/.worktrees/iclr-rebuttal-runs/rebuttal/runs/rb_spend_nemo_c125.jsonl --allow-prereg-divergence --allow-unpushed --llm-replay-rates 8 --llm-injected-latency-file ~/Documents/scratch/thaw/.worktrees/iclr-rebuttal-runs/rebuttal/data/rb_pools/injected_latency_nemotron_c125.json --llm-provider converse --llm-converse-model nvidia.nemotron-super-3-120b --llm-local-labels terra=nemotron,luna=nemotronb --llm-reasoning-effort low --llm-max-output-tokens 4096 --llm-summary-max-output-tokens 2000

Episodes:

- nemotron_LATSTRESS_injected seed 201 attempt 1: loss, survival 0.6082857142857143, cost 17.63 USD
- nemotron_LATSTRESS_injected seed 202 attempt 1: loss, survival 0.708, cost 21.49 USD
- nemotron_LATSTRESS_injected seed 203 attempt 1: loss, survival 0.2382857142857143, cost 6.60 USD
- nemotron_LATSTRESS_injected seed 204 attempt 1: loss, survival 0.9157142857142857, cost 27.73 USD
- nemotron_LATSTRESS_injected seed 205 attempt 1: loss, survival 0.708, cost 22.12 USD

Spend: 95.58 USD settled (cap 110 USD); cap hit: False; completed: True.
Ledger: rebuttal/runs/rb_spend_nemo_c125.jsonl. Traces and logs are not tracked (see the run archive).
