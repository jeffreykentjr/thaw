# Roster check v1: GPT-6 Sol, GPT-6 Luna, Claude Opus 5.5

Run 2026-09-24 in us-east-2 through the Converse instrument (`--llm-controllers
sol,luna6,opus55`). Analysis and recommendation: `docs/reboot/model_roster.md`.

Authorization: the coordinator's task for the roster check, relaying the owner.
Paid calls were limited to the legibility probes and one smoke episode per model,
on `rebuttal/runs/reboot_p2_spend.jsonl` with `--max-spend-usd 10`. Settled:
7.53 USD. The Opus 5.5 row is overstated by 0.40 USD because of the
`extra_tool_call` double count, which is fixed in `llm_agent.py` after this run.

Contents:
- `legibility_{sol,luna6,opus55}.json`: the P1 set on `fog_r60_1x`, seed 1,
  scientist 0, one repetition, effort low. 8 of 8 each.
- `episodes/`: `sol`, `luna6`, `opus55` on `fog_r60_1x`, per-agent, messaging
  off, `assigned16`, seed 1, compaction at 120,000 tokens, `--llm-max-steps`
  150, 120 and 60 per scientist.
- `episodes_b40k/`: `luna6` with `--llm-context-budget 40000`, 120 steps per
  scientist.
- `per_turn.json`: per-turn tokens and cost from the traces, with
  `extra_tool_call` rows excluded and compaction calls billed but not counted
  as turns.
- `cost_explorer_2026-09-24T1413Z.json`: Cost Explorer usage rows for the day,
  taken before the day's GPT-6 usage appeared.

The traces and metrics (about 9 MB) stay on the machine that ran them and are not
committed. Only the summaries, manifests and derived records are.

Commands (from the repository root):

```
THAW_AWS_PROFILE=bedrock THAW_AWS_REGION=us-east-2 \
.venv/bin/python tools/experiments/legibility_probe.py --config fog_r60_1x \
  --provider converse --model global.openai.gpt-6-sol \
  --aws-profile bedrock --aws-region us-east-2 --repetitions 1 \
  --spend-ledger rebuttal/runs/reboot_p2_spend.jsonl \
  --batch-id reboot_roster_check_v1 --max-spend-usd 10 --reserve-usd 1.0 \
  --out rebuttal/runs/reboot_roster_check_v1/legibility_sol.json

THAW_AWS_PROFILE=bedrock THAW_AWS_REGION=us-east-2 \
.venv/bin/python tools/experiments/run_level_matrix.py \
  --out-dir rebuttal/runs/reboot_roster_check_v1/episodes \
  --batch-id reboot_roster_check_v1_episodes \
  --registration none --family fog --architecture per-agent \
  --llm-assigned-latency-ticks 16 --llm-controllers sol,luna6,opus55 \
  --conditions sol_FOGR60_assigned16_peragent --seeds 1 --llm-max-steps 150 \
  --max-spend-usd 10 --spend-ledger rebuttal/runs/reboot_p2_spend.jsonl \
  --episode-cost-estimate-usd 2.25 \
  --sim-binary target/release/thaw-sim --allow-unpushed
```

Cost Explorer check (admin SSO profile; usage records only, so credits are
excluded):

```
import boto3
ce = boto3.Session(profile_name="AdminAccess-ACCOUNT_ID").client("ce", region_name="us-east-1")
ce.get_cost_and_usage(
    TimePeriod={"Start": "2026-09-24", "End": "2026-09-25"}, Granularity="DAILY",
    Metrics=["UnblendedCost", "UsageQuantity"],
    Filter={"Dimensions": {"Key": "RECORD_TYPE", "Values": ["Usage"]}},
    GroupBy=[{"Type": "DIMENSION", "Key": "SERVICE"},
             {"Type": "DIMENSION", "Key": "USAGE_TYPE"}])
```
