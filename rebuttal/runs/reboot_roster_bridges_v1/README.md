# Roster bridges v1

The three follow-ups recommended in `docs/reboot/model_roster.md`, run as one batch
on the P1 gate arm: `fog_r60_1x` (fogged) or `fog_open_1x` (full vision),
per-agent, two scientists, messaging on with wake on message, `assigned16`, the
paused clock, seeds as listed. Results: `docs/reboot/model_roster.md`.

Authorization: the owner has authorized AWS runs when they are the logical next
step. The coordinator relayed that on 2026-09-24 and asked for this batch.
Ledger: `rebuttal/runs/reboot_p2_spend.jsonl`. Hard cap, ledger-wide: the 7.53 USD
the ledger had settled before this batch plus 35 USD, so `--max-spend-usd 42.53`
on every runner.

| block | purpose | condition | seeds | settings | planned USD |
|---|---|---|---|---|---|
| `luna6_r60_*` | GPT-6 Luna bridge, fogged: where does it sit against GPT-5.6 Luna's 0.854? | `luna6_FOGR60_assigned16_peragentmsg` | 1-10 | effort low, budget 120000 | about 5 |
| `luna6_open_*` | GPT-6 Luna bridge, full vision control | `luna6_FOGOPEN_assigned16_peragentmsg` | 1-5 | effort low, budget 120000 | about 2.5 |
| `luna6hi_r60_*` | GPT-6 Luna at effort high, fogged: does it reach Terra's 1.000? | `luna6_FOGR60_assigned16_peragentmsg` | 1-5 | `--llm-reasoning-effort high` | about 3 |
| `luna_b120_*` | context-budget bridge, GPT-5.6 Luna at the current budget | `luna_FOGR60_assigned16_peragentmsg` | 1-10 | budget 120000 | about 11 |
| `luna_b40_*` | context-budget bridge, candidate budget | `luna_FOGR60_assigned16_peragentmsg` | 1-10 | `--llm-context-budget 40000` | about 8 |

Each block is its own out-dir so the runners run in parallel on the machine's
collision-free TCP endpoints. The commands were checked with `--plan-only` and
with the fake provider first.

Command, per block (the wrapper passes the block, condition, seeds, estimate and
extra flags):

```
THAW_AWS_PROFILE=bedrock THAW_AWS_REGION=us-east-2 \
.venv/bin/python tools/experiments/run_level_matrix.py \
  --out-dir rebuttal/runs/reboot_roster_bridges_v1/<block> \
  --batch-id reboot_roster_bridges_v1_<block> \
  --registration none --family fog --architecture per-agent \
  --llm-assigned-latency-ticks 16 --messaging on \
  --llm-controllers luna,luna6 \
  --conditions <condition> --seeds <seeds> \
  --max-spend-usd 42.53 --spend-ledger rebuttal/runs/reboot_p2_spend.jsonl \
  --episode-cost-estimate-usd <estimate> \
  --sim-binary target/release/thaw-sim --allow-unpushed [extra flags]
```

## What happened

Settled: 22.52 USD (the ledger went from 7.53 to 30.06 USD; cap 42.53).

- GPT-6 Luna stalled for minutes at a time (180-second read timeouts, one
  InternalServerException), and 30 of 50 GPT-6 attempts ended as
  `provider_failure`. The GPT-6 blocks were resumed with `--max-attempts 4`. From
  17:12 UTC new attempts ran with the Converse retry fix (commit `03437e54`).
  Full-vision seed 2 failed all four attempts and is missing.
- Effort-high seeds 4 and 5 were moved to their own out-dirs (`luna6hi_r60_c`,
  `luna6hi_r60_d`) to run in parallel, since the runner locks a condition per
  out-dir. `luna6hi_r60_b` then also ran seed 4 (a duplicate that reached the
  horizon too). Its seed 5 attempt was stopped by hand, and that reservation was
  settled at the partial trace cost (0.02 USD). The two refused second runners
  left their invocations in `luna6hi_r60_b/manifest.json`.
- `analysis.json`: every arm's survival, bootstrap intervals, win counts, cost and
  per-turn tokens, and the comparisons. `cost_explorer_2026-09-24T2129Z.json`:
  Cost Explorer usage rows at the end of the batch (no GPT-6 rows yet).

The traces stay on the machine that ran them. Only summaries, manifests and
derived records are committed.
