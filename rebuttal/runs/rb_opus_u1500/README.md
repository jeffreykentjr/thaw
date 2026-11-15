# rb_opus_u1500

Authorization: the owner approved about 900 USD on 2026-11-13 for the ICLR 2027 rebuttal runs, including Claude Opus 5.5 as one added model; hard cap 900 USD across all batches.

Runner commit: 4a17014e03b6fdd853dc62be604eae293b5e70af (worktree rb-opus). Simulator: archived paper binary thaw-sim-d39c71f491bf.
Delay pool: ~/Documents/scratch/thaw/.worktrees/iclr-rebuttal-runs/rebuttal/data/rb_pools/injected_latency_opus55_u1500.json, values_sha256 456558fbd1b37928ddfc4e4b2d022910cefec93744a95ace4d828f0026baab9b.
Registration: paper/data/registrations/rebuttal_2026_11_runs.txt.

Command:

    tools/experiments/run_level_matrix.py --out-dir ~/Documents/scratch/thaw/.worktrees/iclr-rebuttal-runs/rebuttal/runs/rb_opus_u1500 --batch-id rb-opus-u1500 --family latency --conditions terra_LATSTRESS_injected --seeds 201-210 --llm-workers 1 --llm-max-steps 3000 --max-spend-usd 80 --episode-cost-estimate-usd 5 --projection-abort-factor 6 --spend-ledger ~/Documents/scratch/thaw/.worktrees/iclr-rebuttal-runs/rebuttal/runs/rb_spend_opus_u1500.jsonl --allow-prereg-divergence --allow-unpushed --llm-replay-rates 8 --llm-injected-latency-file ~/Documents/scratch/thaw/.worktrees/iclr-rebuttal-runs/rebuttal/data/rb_pools/injected_latency_opus55_u1500.json --llm-provider converse --llm-converse-model global.anthropic.claude-opus-5-5 --llm-local-labels terra=opus55,luna=opus55b --llm-reasoning-effort low --llm-max-output-tokens 4096 --llm-summary-max-output-tokens 2000

Episodes:

- opus55_LATSTRESS_injected seed 201 attempt 1: win, survival 1.0, cost 9.88 USD
- opus55_LATSTRESS_injected seed 202 attempt 1: loss, survival 0.9194285714285715, cost 8.66 USD
- opus55_LATSTRESS_injected seed 203 attempt 1: win, survival 1.0, cost 9.89 USD
- opus55_LATSTRESS_injected seed 204 attempt 1: win, survival 1.0, cost 9.82 USD
- opus55_LATSTRESS_injected seed 205 attempt 1: win, survival 1.0, cost 9.82 USD
- opus55_LATSTRESS_injected seed 206 attempt 1: win, survival 1.0, cost 9.80 USD
- opus55_LATSTRESS_injected seed 207 attempt 1: win, survival 1.0, cost 9.83 USD
- opus55_LATSTRESS_injected seed 208 attempt 1: win, survival 1.0, cost 9.76 USD

Spend: 77.46 USD settled (cap 80 USD); cap hit: True; completed: False.
Ledger: rebuttal/runs/rb_spend_opus_u1500.jsonl. Traces and logs are not tracked (see the run archive).
