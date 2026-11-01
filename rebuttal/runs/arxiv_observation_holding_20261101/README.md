# Observation-only baseline supply screen

Declared November 1 before evaluation. This is free simulator work: zero hosted
model calls and zero model dollars. The earlier 72-episode operating-range
reference used simulator-side observations. This screen instead asks whether a
reference consuming only the model's rendered tool JSON can hold the same full
vision baseline with recorded delays, and whether reacting to buffer pressure
helps against a matched fixed rotation. It admits no model confirmation.

## Inputs and policies

Use the existing two-scientist `econ_m133_b50_1x`, no messaging and no enabled
wildlife. The architecture is separate controllers only. Use the separately
audited Luna and Sol per-agent timing pools, keeping their source seeds 8003
and 8004 distinct. Their raw receipts, costs, clock and replay are revalidated
before launch. The common source validator also checks the two centralized
sources; those are retained as source metadata but are not drawn in this screen.
The reference sees no source model label, seed, config path or simulator state.

`surface-feedback` and `surface-rotation` are identical except for selecting
scientist 0's thermal/biofilter lane. Feedback selects the lowest public buffer
runway (buffer divided by the published drain). Rotation alternates those lanes
at fixed 1000-tick boundaries, independent of their buffers. Scientist 1 supplies
power in both. The rotation interval is frozen; it is not searched after results.

Both policies use only the latest JSON function result and static instructions
actually supplied in the model request. They have no environment or bridge,
receive no between-decision observations, and read no world/config files. They
share energy thresholds, in-flight handling, offered gather/process/deposit
arguments, four-slot batching, and public-route path costs. Source choice and
internal bookkeeping counters do not change their decisions. Without a JSON
observation they pay for Observe; they do not parse the initial text observation.
They retain no hidden factual memory across context compaction. This bounded
policy supports the built-in supply chain and two scientists, not arbitrary
custom goods, research, ecology, fog inference or construction.

## Frozen screen and gates

The initial design is two source pools by two policies by thirty world seeds
701 through 730: 120 episodes. All use eight charged ticks per sampled second,
independent sampler seed world_seed+2000, separate per-scientist streams, a
20000-decision team cap, and a 300-second subprocess limit. The model interface
and fake context settings remain 120000/4000/1024 tokens, medium effort,
stateless Responses and explicit cache simulation. Synthetic token counts are
not measured model use. All billed summary windows remain in draw accounting.

The primary contrast is feedback minus rotation survival fraction on matched
world/sampler seeds, separately for each source. Minimum practical effect is
0.10, or 1800 ticks of the existing horizon. Require a positive lower nominal
paired 95% percentile-bootstrap bound (2000 resamples, seed 7301), competent
median survival at least 0.9, and at least one completing legal trace per source.
Constant paired effects print no interval. Both source conditions must pass for
the overall reference screen to pass. Thirty seeds are a bounded screening
allocation, not model-confirmation power. A later confirmation targets a 95%
interval halfwidth no larger than 0.10 survival fraction and needs its own
sample-size/precision design before any model runs.

Report baseline holding and the policy-effect gate separately. A completing
reference with a failed contrast is not a calibrated feedback task. This is a
policy contrast on one world, not a mechanic-on/off interaction, an architecture
comparison or model inference. Even a passed screen needs its own matched
mechanic controls before any modifier or model claim.

If all competent source conditions hold but the contrast fails, finish gated
out without redesign. If competent holding fails in either source, permit one
predeclared easier-profile repeat using the existing `level0_1x`, unchanged
policies/delays/limits and fresh seeds 801 through 830, sampler seeds 2801 through
2830. This changes the existing demand/buffer bundle; it does not isolate either
knob. The second screen is also 120 episodes. Its exact complete failed initial
record and unchanged timing sources are required by the driver. A second failed
gate ends this card's model work for the sprint. No other policy, rotation
interval, charge rate, task profile or seed search is allowed by this screen.
The resource-loss and coupled-thaw cards remain closed.

## Artifacts, invalid attempts and reproduction

Retain every declared cell, actual command, rendered tool trace, sampled draw,
clock carry, source identity, runner/build/config identity, metric record and
fresh command/score/metric replay. Caps require an exact final snapshot and stay
right-censored, never relabeled losses. Report lower-bound survival with its
censor count. Any cap prevents passing the full reference gate. Source-prefix
censoring remains distinct from reference-episode censoring. Both Sol sources
are finite allowance-censored pools, not an episode-wide latency distribution.
Independent marginal draws do not reproduce chronological context or queueing.

Tool/schema/provider failures produce an incomplete instrument report with no
scientific groups. Preserve it and any original failed replay rather than
promoting rows in place. An instrument repair repeats the complete unchanged
design in a new directory, with the earlier attempt excluded and never pooled.
Terminal delivery counters and unscored metric tails can differ; score/metric
comparisons retain the established witness projections, not whole-trace or
terminal full-snapshot equality claims.

Before the screen, run a four-cell path rehearsal with seed 9001 and a sixty-decision
team cap. It must validate real commands, all draws and capped-snapshot
replay. Its status is rehearsal-only and cannot pass a reference gate. Short
unit/integration development runs are not added to calibration denominators.
An independent input-boundary/instrument review precedes the full sweep; the
completed corpus needs its own independent artifact/readout/replay review.

```sh
.venv/bin/python tools/experiments/run_observation_holding.py \
  --source-batch rebuttal/runs/arxiv_clock_source_context_v3 \
  --source-batch rebuttal/runs/arxiv_clock_source_sol_coverage_v1 \
  --out-dir rebuttal/runs/arxiv_observation_holding_20261101/initial \
  --sim-binary target/headless-research/release/thaw-sim --workers 2
```

`--plan-only` lists all cells without provider calls or output creation.
`--rehearsal` writes the four short cells to a different new directory.
`--check` revalidates all raw source inputs, rows, draws and fresh replays without
rewriting the original artifacts. The conditional repeat uses `--design easier
--initial-dir <complete-initial-directory>` and a separate output directory.
All runs use a clean pushed source revision and the pinned simulator. Raw bulk
artifacts are archived and verified after each closed screen; small metadata
stays in Git. The earlier 44.0127158735 USD hosted-source allocation is unchanged.

The source check consumes the recorded Git revision and requires compatible
Python policy/request/rendering source. The trace check reconstructs every
ordinary decision from its preceding rendered JSON, resetting that input at
provider compaction boundaries. It binds the medium-effort, tool-schema and
observation-rendering settings and rejects inconsistent validity/dispatch labels.
These are consistency and replay checks, not authentication of unsigned raw
observations. The simulation publication rate remains two ticks per simulated
second; the eight-tick charge rate is a distinct latency intervention.


The first short rehearsal remains unchanged as an excluded instrument sample.
Two pre-run rejections identified missing decision/interface binding and skipped
response/second-scientist prompt checks. The repaired producer retains each
scientist's full actual system prompt for input reconstruction. The second
four-cell rehearsal used the same seed/cap/design in `rehearsal_verified`.
Neither short rehearsal contributes to the 120-episode evaluation denominator.
Summary failures and disagreement between response and clock accounting are
invalid instrumentation, not negative task findings.

The verified rehearsal also remains excluded. A further pre-run review found
that undelivered ordinary responses bypassed selected-action reconstruction;
command replay alone cannot validate actions never submitted. The repair checks
their selected action, arguments, output cap, validity and no-delivery metadata
before delivery handling. Supply-profile responses arriving after terminal now
retain the actual tool selection and output cap; other profiles keep their
existing logging. The third unchanged four-cell rehearsal is retained in
`rehearsal_complete_decisions`. Fresh independent instrument acceptance
preceded evaluation. All three short rehearsals remain excluded.

The initial screen is now complete. Both policies hold every baseline episode,
but the feedback contrast fails its declared effect gate; no easier repeat is
allowed. See [results and verified archive](RESULTS.md). The experimental design,
source pools, policy code, gates and evaluation seeds above were not changed.
