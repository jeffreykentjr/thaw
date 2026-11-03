# Scripted storage-rule inference results

The 240 free episodes completed with no instrument errors, and all passed a
fresh independent replay. In each of the two per-agent timing pools, 30 matched
seeds were run with each combination of two cache rules and two scripted
receiver policies. An independent raw-trace audit checked all 240 traces and
recomputed the outcomes and identification witnesses. There were no model calls
or model costs; the fake receiver's token counts are synthetic.

| Reference | Cache rule | Luna-derived wins | Sol-derived wins |
| --- | --- | ---: | ---: |
| Infer from observations | Stable | 30/30 | 30/30 |
| Infer from observations | Loses one unit every 30 ticks | 30/30 | 30/30 |
| Wait until tick 300 | Stable | 30/30 | 30/30 |
| Wait until tick 300 | Loses one unit every 30 ticks | 0/30 | 0/30 |

All inference-reference receivers saw at least two cache readings after the
one scripted store and before withdrawal; the readings uniquely identified
the correct rule from the two stated in the public brief. No other scientist
withdrew stock before that decision. Every delayed spoilage-on episode showed
stock loss and ended partial. Both timing-pool gates passed, with a paired
success interaction of 1.0 and an empirical 95% interval of [1.0, 1.0]. The
identical observed effects make this interval uninformative about variation on
unseen seeds.

The collector is a fixed zero-cost scripted teammate, which is necessary for
the public inference witness: it stores once, then retires. These findings do
not establish the behavior of a team with two model-controlled scientists, or
admit any model confirmation run. The historical Sol pool comes from an
allowance-censored prefix and does not characterize a full-episode latency
distribution. Queueing, network and reasoning components are not separated.

The producer and compatible verifier are frozen at
`archive/storage-inference-source-20261103`. Raw traces, simulator, frozen
pools, commands, the original report, and the independent replay output are in
the private run archive. Restore the recorded data and timing-source batches,
then run `tools/experiments/storage_inference_screen.py --check` with the two
source batches, restored output directory, and matching simulator paths. This
replays recorded decisions without model calls.

The archive is `s3://thaw-reboot-runs-ACCOUNT_ID/fedora-arxiv-storage-inference-20261103/rebuttal/runs/arxiv_storage_inference_20261103/data/`.
Its 1,210-file `SHA256SUMS` has SHA-256
`444b5fddf60e2b71ff13ed75eeade15ac76d3881b3e3d348de2f26ca93ce9a08`;
the complete local manifest passed and the archived manifest and one trace
were downloaded and matched.
