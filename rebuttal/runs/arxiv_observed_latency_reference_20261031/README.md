# Free operating-range diagnostic from observed delay sources

Declared October 31 before this free sweep. Model confirmation stays closed.
No paid model call is allowed: the driver hardcodes the fake provider and the
existing heuristic tool policy. It reads full-vision simulator observations
directly, so it is a scripted reference, not a model or an inference witness.

The exact design is four source pools (Luna and Sol, central and separate
controllers), three charge rates (8, 16 and 32 ticks per sampled second) and six
fresh world seeds 501 through 506: 72 episodes. Each world seed uses independent
sampler seed world_seed+1000, with separate streams per scientist. The world is
`econ_m133_b50_1x`, with no messaging or enabled wildlife. The same reference
policy, action interface, 120000-token fake context budget, 4000-token fake
summary cap and 1024-token fake decision cap apply throughout. A 20000-team-turn
limit and 300-second local subprocess limit keep each free attempt bounded.

Before starting, require all four audited sources and copy their exact frozen
pools. The Luna sources come from the separate explicit revalidation of the
stopped batch (source seed 8003), preserving its failed validation history.
The Sol-only coverage batch uses source seed 8004. No early or failed source,
profile, model or architecture is substituted. The samples include billed
summary windows. Independent draws reproduce the source marginal pool, not
chronological context, cache, provider queueing or correlation between seats.
Sources can be allowance-censored prefixes. Their stopping ticks, window counts
and censoring stay in the declaration and are rechecked against the raw source;
these samples do not estimate a full-episode latency distribution.

The descriptive outcomes are recorded survival, completion/censoring, actual
team and per-scientist command gaps, world command counts and billed draws.
Retain every declared cell and any failure; do not replace or drop capped
attempts. Summaries include all retained survival values as a lower bound if
censored, and publish no groups when instrumentation is incomplete. These six
development seeds do not provide confirmation precision or new admission.
There is one policy and no task-modifier causal contrast; naive/competent paired
calibration remains a separate gate. Central scheduling selects a ready
scientist while separate controllers choose for their own seat, so this is not
an architecture-only or model-performance comparison.

Every attempt retains its actual draws and fractional clock carry, trace,
metric log, unique runner result and exact command/score/metric replay. Capped
attempts must reproduce their final full snapshot. Synthetic token usage is
labeled synthetic and costs zero real model dollars. Hosted source costs are
retained separately, never assigned to the free reference.

```
.venv/bin/python tools/experiments/run_observed_latency_reference.py \
  --source-batch ~/Documents/scratch/thaw/rebuttal/runs/arxiv_clock_source_context_v3 \
  --source-batch ~/Documents/scratch/thaw/rebuttal/runs/arxiv_clock_source_sol_coverage_v1 \
  --out-dir rebuttal/runs/arxiv_observed_latency_reference_20261031/run \
  --sim-binary ~/Documents/scratch/thaw/target/headless-research/release/thaw-sim \
  --workers 2
```

Add `--plan-only` to list all cells without touching the provider or output
directory. Add `--check` after completion to recompute all readouts, validate
every draw and rerun every replay without rewriting the recorded artifacts.
Use a clean pushed runner and inspect the complete artifact audit before
choosing future operating points. None of the three predeclared rates is
selected here for a model campaign.

Source acceptance reconstructs the hosted SDK receipts, cost and clock from
the actual raw trace, rebuilds its pool, and compares saved and fresh exact
replays. A source label or manifest alone is insufficient. Rechecking the free
batch repeats these source checks and binds its complete header/result clock
settings. Terminal references require score and metrics; capped references
require matching full snapshots and achieved ticks. Original failed replay
flags cannot be silently promoted by a later successful check.


## Completed diagnostic and retained failures

[RESULTS.md](RESULTS.md) reports the 72-episode final repeat and its limits.
The two earlier complete 72-cell instrument attempts retain their failed
replays and empty aggregates. They are excluded and never pooled with the
final repeat. [Execution notes](run_notes.md) bind source revisions, the full
fresh check and archive mapping. [The comparison](attempt_comparison.json)
checks scored worlds and command sequences while retaining terminal-charge
and token differences. It does not claim whole-trace equality.

The original instrument review, terminal-dispatch repair review, follow-up
projection review and rebase identity addendum are retained separately from
the independent final-corpus review. The raw archive restores cell payloads;
Git holds the small declarations, rows, reports and frozen source pools.
