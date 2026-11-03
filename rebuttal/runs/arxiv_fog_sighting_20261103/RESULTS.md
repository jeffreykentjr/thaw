# Scripted fogged source-sighting results

The 240 free episodes completed without instrument errors, and a separate
fresh replay of every episode passed. Each of the two per-agent historical
timing pools was tested on 30 paired seeds, with both source locations and both
scripted reference policies. There were no model calls or model costs; token
counts in the fake-provider traces are synthetic.

| Reference | Hidden source | Luna-derived wins | Sol-derived wins |
| --- | --- | ---: | ---: |
| Scout reports, receiver follows | Zone 1 | 30/30 | 30/30 |
| Scout reports, receiver follows | Zone 2 | 30/30 | 30/30 |
| Silent scout, receiver guesses zone 1 | Zone 1 | 30/30 | 30/30 |
| Silent scout, receiver guesses zone 1 | Zone 2 | 0/30 | 0/30 |

Both reference gates passed. Every reporting trace shows the scout observing
the correct site before a valid send, a matching delivery receipt to the
receiver, and a receiver observation of that report before a valid move toward
the site. The silent traces contain no sends. Initial prompts and initial
views match across all four arms on each seed. An independent raw audit checked
these chains and resampled every billed timing window from its frozen pool.
The paired success interaction is 1.0 in both pools, with an empirical 95%
interval of [1.0, 1.0]. This point interval does not quantify uncertainty on
unseen seeds.

This is a bounded scripted test of one information-transfer task. The silent
receiver uses a deliberately simple fixed guess after waiting; the result does
not establish that communication is generally necessary or that a model team
would use the channel. No model confirmation follows. The Sol timing pool is
an allowance-censored prefix, not a full-episode latency distribution, and the
recorded provider, network and reasoning delays are not separately identified.

The producer and compatible replay verifier are frozen at
`archive/fog-sighting-source-20261103`. The private run archive contains the
raw traces, fixed timing pools, simulator, commands, full replay output, and the
independent audit script and output. The audit script records its original
local evaluation path; change that path when using it on a restored archive.
To reproduce the simulator check, restore the matching timing-source batches and
run `tools/experiments/fog_sighting_screen.py --check` from the frozen source,
with the restored output directory and matching simulator paths.

The archive is `s3://thaw-reboot-runs-ACCOUNT_ID/fedora-arxiv-fog-sighting-20261103/rebuttal/runs/arxiv_fog_sighting_20261103/data/`.
Its 1,212-file `SHA256SUMS` has SHA-256
`fa22f524f0ae4f09fd95c29ef4208c9e3ea3cfc6cc42ab968902de84cdea864e`.
The local manifest passed in full; the archived manifest and one trace were
downloaded and matched.
