# Completed Sol latency-source coverage

Both declared settings passed receipt, clock, pool and exact replay validation.
Both are right-censored by the 15 USD conversation guard, not terminal task
outcomes. No failed cell was replaced and no model confirmation is admitted.

| Controllers | Billed windows | Summaries | World commands | Prefix tick | Modeled USD |
| --- | ---: | ---: | ---: | ---: | ---: |
| centralized | 751 | 8 | 264 | 8504 | 13.69739536 |
| per-agent | 1477 | 16 | 228 | 7632 | 26.4759572 |

The first source reaches its allowance before its next request can be issued.
The separate-controller team stops when scientist 0 cannot reserve the next
request; scientist 1 has unused allowance. Every completed response, including
summaries, remains in the pool and usage totals. The refused candidates are
retained as unissued and have no model charge. Gross conservative reservation
throughput is recorded separately and is not modeled actual spend.

The two sources cost 40.17335256 USD. The original 100 USD
grant has used 44.0127158735 USD including every earlier source attempt;
55.9872841265 USD remains. No new unknown model exposure remains.
The old unrelated 1.50 USD shared-ledger reservation remains untouched.

Recompute every captured receipt, source pool, cost and frozen-ledger readout:

```
.venv/bin/python rebuttal/runs/arxiv_clock_source_sol_coverage_v1/analyze.py --check
```

Raw traces, logs, metrics and the pinned executable are preserved through the
standard S3 archive; archive_verification.json records versions and downloaded
SHA-256 matches. Small summaries, manifests, pool files and replay reports are
kept with this record. The raw SDK receipts contain no authentication headers.

These are two Sol source prefixes at seed 8004. The Luna sources use seed 8003
and their separate explicit revalidation preserves the stopped original batch.
Sources remain model/architecture-specific; unlike contexts or source batches
are not pooled. The captured delays do not establish full-episode latency, task
performance, a model ranking or an architecture-only effect. Hosted queueing,
network and hidden reasoning time remain unattributed.
