# Separate revalidation of the stopped Luna source batch

The original batch stopped at its second replay gate after completing both
Luna episodes. Neither Sol setting launched. Its original report, failed
replay log, source summaries, manifests and raw traces remain unchanged.

`accepted_sources.json` is a separate source-only record. It binds each
original trace, log, summary and manifest to a rebuilt pool and fresh exact
replay at the independently reviewed terminal-replay revision. The original
second-attempt status remains failed; the new record accepts its timing source
without rewriting the launch history. The independent report is retained in
`independent_review.md`.

Both sources match every world command, their terminal score and all 18000
scored metric records. Central has 372 commands and 911 billed windows,
including 11 summaries; separate controllers have 442 commands and 2463 billed
windows, including 28 summaries. Physical metric tails reach 18001 and 18002.
These are scored-horizon comparisons, not full terminal-snapshot or seat-view
matches. PUB delivery can omit the last seat views or lag a large physical
control chunk; the reliable terminal-score RPC resolves that boundary.

Exact modeled costs are 0.8548033065 USD central and 2.2530815835 USD separate,
a total of 3.1078848900 USD. Including the initial pilot and failed compatibility
attempt, the original 100 USD grant has used 3.8393633135 USD and has
96.1606366865 USD remaining. All usage is reconciled, and the old unrelated
1.50 USD hold remains. Gross request bounds are separately recorded and can
exceed net limits after verified unused reservations are released.

Recompute receipt, clock, pool, provenance, readout and frozen-ledger checks:

```
.venv/bin/python rebuttal/runs/arxiv_clock_source_context_v3/revalidation/analyze.py --check
```

This requires the raw artifacts at their recorded paths. The S3 archive and
verification record retain both traces, logs, metrics and the pinned simulator;
small manifests and revalidation records are committed. The original outer
`analyze.py` correctly refuses this stopped batch as a fully successful campaign.
Use this explicit revalidation rather than changing the failed report.

Each source is one Luna episode with a particular context and cache history.
No model performance, architecture advantage, future latency distribution or
task confirmation is inferred. Hosted queueing, transport and hidden reasoning
remain unattributed. Measured durations and actual SDK spans are retained; an
enclosing decision timing record can include its summary, so those enclosing
records cannot be added across summary and decision rows. Later sampled arms
use frozen model/architecture-specific pools and independent sampler seeds.
