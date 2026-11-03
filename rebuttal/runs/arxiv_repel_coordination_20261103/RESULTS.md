# Scripted three-scientist repel results

The 240 free episodes passed the coordinated-repel reference gates under both
historical per-agent timing pools. All completed without censoring, and every
episode passed a separate fresh replay. Each timing pool supplied 30 matched
seeds for both contributor thresholds and both scripted references. No model
calls were made; the fake-provider token counts are synthetic.

| Reference | Contributors required | Luna-derived wins | Sol-derived wins |
| --- | ---: | ---: | ---: |
| Coordinated team | 1 | 30/30 | 30/30 |
| Coordinated team | 3 | 30/30 | 30/30 |
| Scientist 0 alone | 1 | 30/30 | 30/30 |
| Scientist 0 alone | 3 | 0/30 | 0/30 |

The paired success interaction was 1.0 for both timing pools. Every paired
seed had the same interaction, so the empirical 95% interval is [1.0, 1.0];
this point interval does not establish precision for unseen seeds. Independent
raw inspection verified that every successful repel named the required distinct
contributors, their completed actions matched valid previous offers and fell
within the action window, and the solo reference never gained another
scientist's contribution. It also checked each of the three sampled timing
streams, matched initial views and prompts, and the absence of hosted calls.

The trace audit found 436 and 573 rejected repel attempts in the solo
three-contributor arms under the Luna- and Sol-derived pools, respectively,
and five across the coordinated arms. Those failures were not credited as
contributions. They include attempts after a scientist ran out of energy while
a creature was still visible, so the task also exposes that a visible target
is not a guarantee the subsequent action will succeed.

All three scientists start in the creature's zone and receive an explicit
repel objective. This establishes a narrow scripted coordination task; it does
not establish navigation, communication, broad wildlife calibration, model
behavior or an architecture ranking. Model confirmation remains closed. The
Sol timing pool is an allowance-censored prefix, not a full-episode latency
distribution; provider, network and reasoning delays are not separately
identified.

The frozen producer predates the correction that describes zero base drain as
conditional in the controller prompt. The scripted policies use observations
rather than that prose; future model studies must assess the corrected prompt.
It also predates the explicit description of the repeating Repel order; the
simulator already used that behavior during the screen.

The producer and replay verifier are frozen at
`archive/repel-coordination-source-20261103`. To reproduce the simulator check,
run `tools/experiments/repel_coordination_screen.py --check` from that source
with the retained output, matching simulator binaries and timing-source batches.
The independent audit accepts the restored data directory as its argument.

The checksummed bundle is archived in the private run bucket under
`fedora-arxiv-repel-coordination-20261103/rebuttal/runs/arxiv_repel_coordination_20261103/data/`.
The remote object count and total bytes match, and a downloaded checksum list
and one trace match their local originals.
