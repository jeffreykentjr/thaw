# Latency-source owner approval

# Approved latency-source pilot

Recorded October 31, 2026, before any hosted call in this batch.

The owner approved the proposed four-cell latency-source pilot in this session:

> yes, approved $100. keep working

The preceding request was for at most 60 USD of additional modeled spend for
the four cells in [the source specification](../../../docs/reboot/headless_clock_probe.md).
The owner's approved maximum is 100 USD additional. This first pilot retains
the reviewed 60 USD ledger envelope and leaves 40 USD unallocated. No model
confirmation or gated-out mechanic is admitted by this approval.

The shared ledger initially commits 20.994841685 USD, including the existing
unresolved 1.50 USD reservation. The pilot's fixed cumulative ceiling remains
80.994841685 USD. Its request allowances remain 5 USD per conversation, with
10 USD central-cell and 20 USD separate-controller reservation floors. These
limits are conservative modeled amounts at the configured price basis, not
invoice reconciliation. Unknown usage retains its full ledger reservation.

The cells are GPT-6 Luna medium and GPT-6 Sol medium, each under a central
controller and separate controllers, seed 8001, `econ_m133_b50_1x`, full vision,
no messaging, measured latency charged at eight ticks per second. Each uses
stateless Responses, explicit caching, by-ID reasoning replay, a 120000-token
context budget, a 4000-token summary cap, a 1024-token decision cap, at most
4000 team decisions and four hours. There is one attempt per cell. All source
accounting, served-model and exact-replay gates must pass before the next cell.

The simulator is `target/headless-research/release/thaw-sim`, SHA-256
`cd5668be9d986a52e5c4df89d30370bfd5d6a8242c5dde6ad43b17599a080657`.
The runtime code is the merged, green-CI revision `a0dae9a0e`; the launch
manifest records the pushed authorization revision actually used. The prior
free rehearsals and independent audits are linked in the source specification.

Launch from a clean, pushed checkout:

```
THAW_AWS_PROFILE=bedrock THAW_AWS_REGION=us-east-1 \
AWS_REGION=us-east-1 .venv/bin/python -u tools/experiments/clock_source_probe.py \
  --out-dir rebuttal/runs/arxiv_clock_source_v1 \
  --sim-binary target/headless-research/release/thaw-sim \
  --provider mantle --execute \
  --approval-record rebuttal/runs/arxiv_clock_source_v1_authorization/README.md
```

The driver copies this authorization to the batch README before launching its
first child. Each matrix invocation records the exact command, runner, binary,
configuration, response schedule and costs. The batch report retains every
attempt and stops on the first failed child or source gate. Source pools do
not establish task performance or an episode-wide latency distribution.

## Completed source pilot

All four declared cells passed source accounting, pool construction and exact
command, metrics and final-snapshot replay. All four were allowance-censored.
The batch made no replacement attempt and admitted no model confirmation.

| model | controllers | billed windows | summaries | stop tick of 18000 | median team command gap | modeled USD |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| GPT-6 Luna medium | central | 97 | 1 | 2021 | 34 | 0.082640805 |
| GPT-6 Luna medium | separate | 264 | 2 | 1737 | 24 | 0.212359350 |
| GPT-6 Sol medium | central | 20 | 0 | 187 | 7 | 0.151706390 |
| GPT-6 Sol medium | separate | 38 | 0 | 177 | 23 | 0.284162670 |

Total known and settled modeled cost is **0.730869216 USD**. The frozen ledger
snapshot commits 21.725710901 USD across campaigns, retaining the pre-existing
unknown 1.50 USD reservation. This batch has no unresolved reservation.

The original prelaunch prose described 20 USD separate-controller reservation
floors. The actual command passed scalar 20, which the matrix multiplies by
the two scientists, so each such cell reserved 40 USD. The observed peak global
commitment, 61.441548231 USD, remained below the fixed 80.994841685 USD ceiling.
The source manifests and ledger preserve this discrepancy; no records are
rewritten to match the intended floor.

Luna reached the token-compaction threshold in both architectures. Sol
stopped below 29000 prompt tokens and issued only two central or three separate
world commands. Its command-gap medians have one or two intervals and cannot
set a reliable operating range. These unequal, early prefixes do not identify
architecture effects, performance rankings or full-episode latency distributions.

The current guard never releases an unused worst-case request allowance,
even after a verified cheap response. A follow-up will test opt-in reconciliation
of verified usage while preserving the before-request bound and full holds for
unknown usage. It will use the same original 100 USD authorization, count this
batch's cost against that total, retain this censored corpus and declare new
source settings before any follow-up call. Gated-out mechanics remain closed
to model confirmation.

Recompute the retained readouts from the frozen source and ledger snapshot:

```
.venv/bin/python rebuttal/runs/arxiv_clock_source_v1/analyze.py --check
```

`analysis.json` contains token/cache and per-controller cost totals, latency
windows, prompt coverage, actual command gaps and source bindings. `report.json`
retains every launched condition, exact child command and replay result. Each
child manifest identifies runtime code `a0dae9a0e` and the reviewed release
binary. Raw traces, controller logs and metrics are retained for S3 archiving.

Known evidence limits: the summary control row repeats the following
decision response ID; the actual summary ID survives on that decision as
`summary_response_id`. The original billed summary duration has 0.1 ms precision.
Full serialized SDK request preimages were not retained. These limitations do
not invalidate the recorded cost or action-schedule replay, but must be repaired
or accounted for before stronger primary-instrument claims.

## Archive

The twenty raw trace, controller-log, metrics and replay-log files were archived
as 4,459,496 bytes under `fedora-arxiv-clock-source-v1-20261031` in the project
S3 bucket. A batch-only staging checkout prevented unrelated run files from
being copied. Each of the four model traces was fetched back and its SHA-256
matched the frozen pool. [The verification record](archive_verification.json)
retains the remote keys, sizes, version IDs and hashes. Small records are
committed; this is a private run archive, not a released dataset.
