# Scripted commander and separate-scientist weather results

The free screen completed 720 paired episodes: 30 seeds for each weather-aware
and static policy in each weather world, under four historical timing pools
and two fixed-delay controls. Both the commander and separate-scientist teams
are scripted, use full vision, and receive no messages. No model was called;
model cost and actual model tokens are zero. The synthetic token figures in the
raw traces do not estimate a model's token use or cost.

All six reference gates passed. In every condition, the weather-aware team won
all 30 episodes with and without the disruption. The static team won all 30
without disruption and lost all 30 with disruption at tick 5,066 of 18,000.
The paired interaction was 12,934 ticks in every seed. Its empirical 95%
bootstrap interval is [12,934, 12,934]; the identical observations do not
quantify uncertainty for unseen seeds. These outcomes establish a scripted
contrast in this task, not a model result, architecture ranking, or admission
to model confirmation.

| Timing source and team | Median team commands: aware off / aware on / static off / static on |
| --- | --- |
| Luna-derived, commander | 330 / 292 / 330 / 47 |
| Luna-derived, separate scientists | 415 / 352.5 / 415 / 52.5 |
| Sol-derived, commander | 413 / 352 / 413 / 54 |
| Sol-derived, separate scientists | 446 / 384 / 446 / 58 |
| Fixed delays, commander | 407 / 347 / 407 / 54 |
| Fixed delays, separate scientists | 370 / 324 / 370 / 49 |

The fixed delays are nominal controls for opportunities, not equal realized
command counts. The historical Sol sources are allowance-censored prefixes;
none of these one-episode pools establishes a full latency distribution.
Provider, network and inference components remain unattributed. The observed
survival contrast is constant in this deterministic scenario and is not evidence
that either architecture generally performs better.

The initial screen retained three instrument errors caused by a valid response
after terminal-clipped compaction. Their raw decisions were not repeated. The
repaired rows were reconstructed from the original traces and replayed; all
other rows remain unchanged. A separate full replay of all 720 repaired rows
passed. Its first two attempts stopped at simulator startup handshake timeouts;
the failures are retained with the successful third audit. The third uses a
bounded, logged retry only for that startup handshake. A later reporting
correction preserves the original repaired report and makes its constant
bootstrap intervals explicit; an independent audit confirmed no outcome or
gate changed. Missing intervals for nonconstant results now fail closed.

The frozen producer is `archive/commander-weather-producer-20261103`; the
original replay verifier is `archive/commander-weather-validator-20261103`.
The compatible verifier with the interval correction is
`archive/commander-weather-corrected-verifier-20261103`. The private raw
archive and restore details are recorded in the run archive. Reproduction
uses the matching simulator and timing-source archives and runs
`tools/experiments/commander_weather_bridge.py --check --repaired --corrected`
from the corrected verifier, with the two source batches and simulator paths.

The archive is `s3://thaw-reboot-runs-ACCOUNT_ID/fedora-arxiv-commander-weather-20261103/rebuttal/runs/arxiv_commander_weather_20261102/data/`.
Its 3,620-file `SHA256SUMS` has SHA-256
`243bc69c06b00a3e82bb6643d30ab43da8fc4bb93d0959316bec064d40217c81`.
The local manifest passed in full; the archived manifest, one trace and the
simulator were downloaded and matched.
