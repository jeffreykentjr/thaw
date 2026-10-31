# Headless clock and reference instrument validation

The October 31 repairs support the [expanded-paper research program](headless_validation.md).
They do not replace its task admission gates or authorize model calls.

## Clock instrument

Decision traces now retain observed provider-call spans, runner retry/backoff,
local residual time and full-precision clock inputs. Queueing, network and
hidden reasoning remain unattributed when unavailable. Inputs retain requested
and actual billed ticks, fractional carry and terminal clipping. Strict measured
latency pools include billed summaries and zero-tick calls and bind model and
controller architecture. Failed requests without output retain the historical
nonbilling rule. An opt-in model-only sampled clock gives scripted seats the
same zero inference charge in measured and sampled conditions.

Reproduce the free instrument check with:

```
.venv/bin/python tools/experiments/check_headless_clock.py \
  --sim-binary target/headless-research/debug/thaw-sim \
  --out-dir target/headless-clock-check
```

Both commander and separate-controller setups run measured and sampled
synthetic requests, retaining each trace, source pool, command, runner result
and exact replay report. All four cases reproduced final simulator snapshots
and action landing schedules in independent review. These short capped episodes
validate accounting and replay, not task difficulty or hosted provider behavior.
Synthetic token counts have zero model cost.

Independent review caught and verified repairs for three concrete failures:
new observed timestamps initially broke null-fork equality; a response paid for
after terminal was omitted from uncapped team token totals; and malformed
truthy billing flags or boolean charge counts entered a strict source pool.
Only observed timing is excluded from deterministic fork comparisons; applied
clock inputs remain compared. A terminal-during-compaction probe also verified
one billing event, actual terminal clipping and complete response token totals.

Focused checks cover failed request billing, timing arithmetic, strict pool
validation, both controller setups, compaction, terminal responses and fork
continuations. The screenshot evidence repair separately passed the full
self-play helper suite and independent collision/retry/cleanup probes; it is
not a new visual-acceptance claim. Larger viewer drafts retain their existing
[restart records](../play/outstanding_pr_retirement.md).

## Scripted reference gate

The [free calibration record](../../rebuttal/runs/arxiv_headless_calibration_20261031/README.md)
predeclares the first current-build reference sweep. It screens timing,
joint-action, communication, stalker response and unreliable-teammate tasks.
Every result still forbids model confirmation pending the program's remaining
controls. Economy, ecology, research, generated tasks and other implemented
features retain their gaps in the program's coverage table.

The existing four-scientist development card now rechecks its archived source
schedule and reports its actual unrun model-legibility status. This repairs a
historical card adapter; it does not grant benchmark admission. Other archived
cards and their prior failure outcomes remain unchanged.

## First reference results

All 570 episodes completed and their retained evidence passed independent
validation after correcting the parser for auxiliary messaging records.
Timing and evidence-reading teammate detection pass their reference screens.
Rallying and messaging have positive effects but fail competent-team holding;
the stalker response policy performs worse than its blind counterpart. Those
three settings are gated out. The [run record](../../rebuttal/runs/arxiv_headless_calibration_20261031/README.md)
retains exact results, original validation errors and the readout repair.

Public generated-research checks also pass twenty-four planning/passive pairs.
Observation probes distinguish a finite class of spoilage intervals before
stock retrieval and preserve hidden-outcome ambiguity until commitment.
These are bounded development witnesses; the program still requires task
calibration and matched controls before any new model confirmation.
