# Scripted pollution cleanup results

The redesigned 240-episode screen passed its scripted reference gates under
both historical per-agent timing pools. Each pool supplied 30 matched seeds for
both spill sizes and both policies. There were no model calls or model costs;
token counts in the fake-provider traces are synthetic.

| Reference | Spill | Luna-derived wins | Sol-derived wins |
| --- | --- | ---: | ---: |
| Observe pollution and clean | Tiny | 30/30 | 30/30 |
| Observe pollution and clean | Large | 30/30 | 30/30 |
| Leave the spill | Tiny | 30/30 | 30/30 |
| Leave the spill | Large | 0/30 | 0/30 |

The paired survival interaction was 276.43 ticks, with a 95% paired bootstrap
interval of [273.13, 279.83], under the Luna-derived pool, and 280.93 ticks
[278.17, 283.43] under the Sol-derived pool. All missions required a HeatCell
delivery and began with outpost integrity 10, biofilter buffer 2 and zero base
drain. These tight settings are specific to the candidate, not a calibration of
the rest of the game.

An independent raw audit checked all 240 traces, first observations and prompt
matching, production and delivery, observable cleanup, persistent idle spills,
and all 37,601 billed timing windows. A separate fresh replay of every episode
passed. The first 240-episode attempt is incomplete: in five matched seed and
pool sets, the cleaner first observed the world after production had already
created the spill. The redesign delayed production until tick 200, preserved
the original matching gate, and used fresh seeds. Both attempts and the audit
are retained, including the failure.

The reference task demonstrates a consequential visible cleanup decision in a
bounded setting. It does not show that models clean effectively or that
pollution difficulty is broadly calibrated. The Sol pool is an
allowance-censored prefix, not a full-episode latency distribution; provider,
network and reasoning delays are not separately identified. Model confirmation
remains closed.

The frozen producer predates the correction that describes zero base drain as
conditional in the controller prompt. The scripted policies use observations
rather than that prose; future model studies must assess the corrected prompt.

The producer and replay verifier are frozen at
`archive/pollution-cleanup-redesign-source-20261103`; the rejected attempt is
at `archive/pollution-cleanup-source-20261103`. Reproduce the full replay using
`tools/experiments/pollution_cleanup_screen.py --check`, the retained output,
matching simulator binaries and timing-source batches. The independent audit
script stores its original local paths; update them when restoring the data.

The checksummed redesigned screen and rejected first attempt are archived in
the private run bucket under `fedora-arxiv-pollution-cleanup-redesign-20261103`
and `fedora-arxiv-pollution-cleanup-failed-20261103`, respectively, at
`rebuttal/runs/arxiv_pollution_cleanup_20261103/data/`. For each bundle the
remote object count and total bytes match, and a downloaded checksum list and
one trace match their local originals.
