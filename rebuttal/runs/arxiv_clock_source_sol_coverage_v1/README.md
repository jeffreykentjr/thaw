# Latency-source owner approval

# Sol source coverage within the existing owner grant

Recorded before any SDK call in this separately declared batch. The existing
owner approval is:

> yes, approved $100. keep working

The first pilot, failed compatibility attempt and both completed Luna sources
have used 3.8393633135 USD modeled cost. Independent receipt reconstruction
found no unknown usage. The remaining original approval is 96.1606366865 USD.
The old unrelated 1.50 USD reservation remains untouched.

The prior four-cell source batch stopped on intermittent terminal PUB delivery
in its second replay. Its original stopped report remains unchanged. Both
Luna sources now independently replay their commands, scores and metrics, but
that does not resume the driver or rewrite its launch history. No Sol source
launched in that batch. This allocation covers only those two missing Sol
sources, not replacement Luna runs or model confirmation.

The fixed `sol-coverage` profile uses GPT-6 Sol medium on Mantle us-east-1,
under central and separate scientist controllers, seed 8004, full vision,
`econ_m133_b50_1x`, no messaging, measured latency at eight ticks/second,
stateless Responses with explicit caching and by-ID reasoning replay,
120000-token context, 4000-token summary and 1024-token decision caps,
4000 team decisions and four hours per cell. Each of three conversations has
a 15 USD modeled limit, totaling at most 45 USD within the remaining original
grant. Shared-ledger team floors remain 15 and 30 USD. Its fixed cumulative
ledger ceiling remains 120.994841685 USD. All guarded calls reserve first;
unknown usage retains its entire hold and halts further requests.

There is one attempt per cell and one model cell at a time. Accounting,
source-pool and exact replay validation precede the next launch. Any failure
stops the batch and remains retained. The paid launch waits for a free active
rehearsal, independent terminal-replay/profile review and green CI. Use the
same pinned release simulator SHA-256
`cd5668be9d986a52e5c4df89d30370bfd5d6a8242c5dde6ad43b17599a080657`.

```
THAW_AWS_PROFILE=bedrock THAW_AWS_REGION=us-east-1 \
AWS_REGION=us-east-1 .venv/bin/python -u tools/experiments/clock_source_probe.py \
  --profile sol-coverage --provider mantle --execute \
  --sim-binary target/headless-research/release/thaw-sim \
  --out-dir rebuttal/runs/arxiv_clock_source_sol_coverage_v1 \
  --approval-record rebuttal/runs/arxiv_clock_source_sol_coverage_v1_authorization/README.md
```

Sources remain conditional on their episode, architecture and context history;
they do not establish model rankings or a provider-wide latency distribution.
Subsequent scripted sampling records the different source seeds rather than
pooling unlike model/architecture sources. Primary task experiments still need
their own admission, measured/sampled controls and authorized frozen design.
