# rb_opus_smoke

Authorization: the owner approved about 900 USD on 2026-11-13 for the ICLR 2027 rebuttal runs, including Claude Opus 5.5 as one added model; hard cap 900 USD across all batches.

Runner commit: 4a17014e03b6fdd853dc62be604eae293b5e70af (worktree rb-opus). Simulator: archived paper binary thaw-sim-d39c71f491bf.
Delay pool: none (the model's own measured latency).
Registration: paper/data/registrations/rebuttal_2026_11_runs.txt.

Command:

    tools/experiments/run_level_matrix.py --out-dir ~/Documents/scratch/thaw/.worktrees/iclr-rebuttal-runs/rebuttal/runs/rb_opus_smoke --batch-id rb-opus-smoke --family latency --conditions terra_LATSTRESS_replay_f3 --seeds 201 --llm-workers 1 --llm-max-steps 3000 --max-spend-usd 15 --episode-cost-estimate-usd 5 --projection-abort-factor 6 --spend-ledger ~/Documents/scratch/thaw/.worktrees/iclr-rebuttal-runs/rebuttal/runs/rb_spend_opus_smoke.jsonl --allow-prereg-divergence --allow-unpushed --llm-replay-rates 2,4,8,16 --llm-provider converse --llm-converse-model global.anthropic.claude-opus-5-5 --llm-local-labels terra=opus55,luna=opus55b --llm-reasoning-effort low --llm-max-output-tokens 4096 --llm-summary-max-output-tokens 2000

Episodes:

- opus55_LATSTRESS_replay_f3 seed 201 attempt 1: loss, survival 0.5845714285714285, cost 2.92 USD

Spend: 2.92 USD settled (cap 15 USD); cap hit: False; completed: True.
Ledger: rebuttal/runs/rb_spend_opus_smoke.jsonl. Traces and logs are not tracked (see the run archive).
