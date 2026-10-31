# Longer latency-source allocation

Recorded October 31, 2026, before any hosted call in this batch.
The owner authorized up to 100 USD additional modeled spend in this session:

> yes, approved $100. keep working

This reuses that authorization, not a further 100 USD. The first pilot used
0.730869216 USD and remains retained, audited and archived. Its conservative
gross allowance censored Sol after two or three world commands, which cannot
determine a sustained command-gap operating range. The follow-up implements
the [declared context profile](../../../docs/reboot/headless_clock_probe.md#longer-source-follow-up)
with verified-usage settlement and complete normalized SDK receipts. Paid
launch requires independent repair review and green integration CI.

There are four serial source cells: GPT-6 Luna medium and GPT-6 Sol medium,
each with central and separate scientist controllers. They retain the initial
pilot's scenario, clock, models, information, output limits and context budget,
use fresh seed 8002, and allow at most 4000 team decisions and four hours per
cell. There is one attempt per cell. Failed cells remain retained and stop the
batch; no automatic replacement or model confirmation is authorized.

Each of six conversations has a 15 USD modeled limit, at most 90 USD combined.
The matrix must reserve at least 15 USD for a central team and 30 USD for a
separate-controller team, regardless of lower observed historical costs.
Every SDK call reserves its complete conservative bound before inference.
Only a matching completed response with fresh ID and verified token usage can
replace that hold with its actual modeled cost. Unknown usage retains the full
hold and stops further requests; the cell's shared-ledger reservation remains
unresolved. This is not external invoice reconciliation.

The shared ledger is `rebuttal/runs/reboot_spend.jsonl`. It initially committed
20.994841685 USD, including an old unresolved 1.50 USD that remains reserved.
After the first pilot it commits 21.725710901 USD. The original 100 USD grant
leaves 99.269130784 USD. The fixed cumulative ceiling is 120.994841685 USD;
never raise it to offset spending by another batch. The follow-up's 90 USD
suballocation fits the remaining approval, including failures and summaries.

Launch from the merged, clean, pushed revision after CI passes:

```
THAW_AWS_PROFILE=bedrock THAW_AWS_REGION=us-east-1 \
AWS_REGION=us-east-1 .venv/bin/python -u tools/experiments/clock_source_probe.py \
  --profile context --provider mantle --execute \
  --sim-binary target/headless-research/release/thaw-sim \
  --out-dir rebuttal/runs/arxiv_clock_source_context_v2 \
  --approval-record rebuttal/runs/arxiv_clock_source_context_v2_authorization/README.md
```

The simulator SHA-256 is
`cd5668be9d986a52e5c4df89d30370bfd5d6a8242c5dde6ad43b17599a080657`.
The immutable source plan, runtime commit, request/response schedules, prices,
actual cost, failures and exact replay checks remain in the run artifacts.
The driver must validate every source before launching the next cell. These
are developmental latency sources, not representative episode-wide latency,
performance rankings or confirmation data. Mechanic admission remains closed.
