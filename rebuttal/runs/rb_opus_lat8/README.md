# rb_opus_lat8

Authorization: the owner approved about 900 USD on 2026-11-13 for the ICLR 2027 rebuttal runs, including Claude Opus 5.5 as one added model; hard cap 900 USD across all batches.

Runner commit: 4a17014e03b6fdd853dc62be604eae293b5e70af (worktree rb-opus). Simulator: archived paper binary thaw-sim-d39c71f491bf.
Delay pool: none (the model's own measured latency).
Registration: paper/data/registrations/rebuttal_2026_11_runs.txt.

Command:

    tools/experiments/run_level_matrix.py --out-dir ~/Documents/scratch/thaw/.worktrees/iclr-rebuttal-runs/rebuttal/runs/rb_opus_lat8 --batch-id rb-opus-lat8 --family latency --conditions terra_LATSTRESS_replay_f3 --seeds 202-210 --llm-workers 1 --llm-max-steps 3000 --max-spend-usd 70 --episode-cost-estimate-usd 5 --projection-abort-factor 6 --spend-ledger ~/Documents/scratch/thaw/.worktrees/iclr-rebuttal-runs/rebuttal/runs/rb_spend_opus_lat8.jsonl --allow-prereg-divergence --allow-unpushed --llm-replay-rates 2,4,8,16 --llm-provider converse --llm-converse-model global.anthropic.claude-opus-5-5 --llm-local-labels terra=opus55,luna=opus55b --llm-reasoning-effort low --llm-max-output-tokens 4096 --llm-summary-max-output-tokens 2000

Episodes:

- opus55_LATSTRESS_replay_f3 seed 202 attempt 1: loss, survival 0.6028571428571429, cost 3.12 USD
- opus55_LATSTRESS_replay_f3 seed 203 attempt 1: loss, survival 0.5642857142857143, cost 2.92 USD
- opus55_LATSTRESS_replay_f3 seed 204 attempt 1: loss, survival 0.5165714285714286, cost 2.56 USD
- opus55_LATSTRESS_replay_f3 seed 205 attempt 1: loss, survival 0.5568571428571428, cost 2.84 USD
- opus55_LATSTRESS_replay_f3 seed 206 attempt 1: loss, survival 0.5734285714285714, cost 2.88 USD
- opus55_LATSTRESS_replay_f3 seed 207 attempt 1: loss, survival 0.5645714285714286, cost 2.99 USD
- opus55_LATSTRESS_replay_f3 seed 208 attempt 1: loss, survival 0.49457142857142855, cost 2.44 USD
- opus55_LATSTRESS_replay_f3 seed 209 attempt 1: loss, survival 0.5834285714285714, cost 2.94 USD
- opus55_LATSTRESS_replay_f3 seed 210 attempt 1: loss, survival 0.5671428571428572, cost 2.90 USD

Spend: 25.59 USD settled (cap 70 USD); cap hit: False; completed: True.
Ledger: rebuttal/runs/rb_spend_opus_lat8.jsonl. Traces and logs are not tracked (see the run archive).
