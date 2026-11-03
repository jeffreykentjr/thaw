# Scripted quake repair results

The 240 free episodes passed the quake-repair reference gates under both
historical per-agent timing pools. All completed without censoring, and every
episode passed a separate fresh replay. Each pool supplied 30 matched seeds
for both worlds and both scripted references. There were no hosted model
calls; the fake-provider token counts are synthetic.

| Reference | Quake | Luna-derived wins | Sol-derived wins |
| --- | --- | ---: | ---: |
| Repair visible damage | Absent | 30/30 | 30/30 |
| Repair visible damage | Present | 30/30 | 30/30 |
| Ignore damage | Absent | 30/30 | 30/30 |
| Ignore damage | Present | 0/30 | 0/30 |

The paired success interaction was 1.0 under both pools. Every paired seed had
the same interaction, so the empirical 95% interval is [1.0, 1.0]; this point
interval does not measure uncertainty on unseen seeds. An independent raw audit
checked all 240 traces, the one-variable configuration difference, matched
prompts and initial views, visible damage, the offered repair and observed
recovery, and 32,423 sampled clock windows. The action schedule, score and
metrics of every episode passed a fresh replay.

These missions assign building and repair to scientist 0 while scientist 1
observes. They isolate a consequential repair decision in this setting, not
team coordination, general construction difficulty, model behavior or an
architecture ranking. The original 600-tick example failed the early
development probe under sampled delays; the 800-tick setting was selected before
these fresh evaluation seeds. The Sol timing source is an allowance-censored
prefix, not a full-episode latency distribution; provider, network and
reasoning delays are not separately identified. Model confirmation remains
closed.

The frozen producer and replay verifier are at
`archive/quake-repair-source-20261103`. Reproduce the simulator check using
`tools/experiments/quake_repair_screen.py --check`, the retained output,
matching simulator binaries and timing-source batches. The independent audit
script stores its original source path; update that path and set
`QUAKE_AUDIT_ROOT` when using a restored archive.

The checksummed bundle is archived in the private run bucket under
`fedora-arxiv-quake-repair-20261103/rebuttal/runs/arxiv_quake_repair_20261103/data/`.
The remote object count and total bytes match, and a downloaded checksum list
and one trace match their local originals.
