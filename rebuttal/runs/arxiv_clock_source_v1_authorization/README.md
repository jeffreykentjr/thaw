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
