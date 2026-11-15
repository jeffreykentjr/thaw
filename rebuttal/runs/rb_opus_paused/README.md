# rb_opus_paused

Authorization: the owner approved about 900 USD on 2026-11-13 for the ICLR 2027 rebuttal runs, including Claude Opus 5.5 as one added model; hard cap 900 USD across all batches.

Runner commit: 4a17014e03b6fdd853dc62be604eae293b5e70af (worktree rb-opus). Simulator: archived paper binary thaw-sim-d39c71f491bf.
Delay pool: none (the model's own measured latency).
Registration: paper/data/registrations/rebuttal_2026_11_runs.txt.

Command:

    tools/experiments/run_level_matrix.py --out-dir ~/Documents/scratch/thaw/.worktrees/iclr-rebuttal-runs/rebuttal/runs/rb_opus_paused --batch-id rb-opus-paused --family latency --conditions terra_LATSTRESS_paused --seeds 201-205 --llm-workers 1 --llm-max-steps 3000 --max-spend-usd 110 --episode-cost-estimate-usd 17 --projection-abort-factor 6 --spend-ledger ~/Documents/scratch/thaw/.worktrees/iclr-rebuttal-runs/rebuttal/runs/rb_spend_opus_paused.jsonl --allow-prereg-divergence --allow-unpushed --llm-replay-rates 2,4,8,16 --llm-provider converse --llm-converse-model global.anthropic.claude-opus-5-5 --llm-local-labels terra=opus55,luna=opus55b --llm-reasoning-effort low --llm-max-output-tokens 4096 --llm-summary-max-output-tokens 2000

Episodes:

- opus55_LATSTRESS_paused seed 201 attempt 1: win, survival 1.0, cost 21.33 USD
- opus55_LATSTRESS_paused seed 202 attempt 1: win, survival 1.0, cost 25.62 USD
- opus55_LATSTRESS_paused seed 203 attempt 1: win, survival 1.0, cost 22.10 USD
- opus55_LATSTRESS_paused seed 204 attempt 1: win, survival 1.0, cost 23.84 USD

Spend: 92.90 USD settled (cap 110 USD); cap hit: True; completed: False.
Ledger: rebuttal/runs/rb_spend_opus_paused.jsonl. Traces and logs are not tracked (see the run archive).
