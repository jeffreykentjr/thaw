# Weather supply under current controller instructions

The earlier weather supply screen was repeated with the current controller
instructions. It used the same 30 seeds, weather-on and weather-off worlds,
weather-aware and static scripted policies, and both historical per-agent
sampled-delay pools. All 240 episodes completed, and a separate fresh replay
checked every action schedule, score and metric record. Both pools passed the
scripted reference gate:

| Team | Weather off | Weather on |
| --- | ---: | ---: |
| Weather-aware | 30/30 wins | 30/30 wins |
| Static | 30/30 wins | 0/30 wins |

The paired mean interaction was 12,934 survival ticks out of 18,000 in each
pool. All observed effects were identical; this is not uncertainty evidence
for unseen seeds. This is a compatibility repeat on the same seeds, not a
held-out test or a model result. The historical Sol pool is an
allowance-censored prefix. No model calls were made and model confirmation
remains closed.

The producer is `archive/weather-current-20261104`. The simulator SHA-256 is
`ae181887c56226dc9538688b8a7fb84066bc6643a97171365da5cc2f7aab60ec`;
the historical timing-source simulator SHA-256 is
`cd5668be9d986a52e5c4df89d30370bfd5d6a8242c5dde6ad43b17599a080657`.
The raw data, both simulators, verification log and per-file checksums are
archived under `weather-current-20261104`. The archive has 1,211 objects; the
SHA-256 of `SHA256SUMS` is
`00896f0ec481f9e00bfa3bd4cf161b55cb0d8b4955c801f70984fee8f0f93db4`.
The downloaded manifest and a sampled raw trace matched their local hashes.

With the two retained source batches and matching executable binaries, run
from the repository root at the producer tag to repeat the fresh replay:

```sh
chmod +x /path/to/data/thaw-sim /path/to/data/source-thaw-sim
.venv/bin/python tools/experiments/run_weather_supply.py \
    --source-batch rebuttal/runs/arxiv_clock_source_context_v3 \
    --source-batch rebuttal/runs/arxiv_clock_source_sol_coverage_v1 \
    --out-dir /path/to/data --sim-binary /path/to/data/thaw-sim \
    --source-sim-binary /path/to/data/source-thaw-sim --design current --check --workers 6
```

The retained artifacts contain original absolute paths. Restore them at their
recorded locations when rerunning this verifier; relocation was not validated
for the weather repeat.
