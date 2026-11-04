# Quake repair with current controller instructions

The earlier quake-repair screen was repeated after correcting the resource
estimate instructions. The same 30 seeds, two worlds, two scripted teams and
two sampled timing pools were used. All 240 episodes completed, and every
session passed a separate fresh replay of the action schedule, score and
metrics. Both pools passed the scripted reference gate:

| Team | Quake absent | Quake present |
| --- | ---: | ---: |
| Repair visible damage | 30/30 | 30/30 |
| Ignore damage | 30/30 | 0/30 |

The paired success interaction was 1.0 for each pool. These are the original
development seeds, not an independent held-out evaluation. The Sol timing
pool is an allowance-censored historical prefix. No model calls were made,
and the result does not admit model confirmation.

The producer is `archive/quake-current-20261103`. The simulator SHA-256 was
`ae181887c56226dc9538688b8a7fb84066bc6643a97171365da5cc2f7aab60ec`.
The raw data, simulator, verification log and per-file checksums are in the
private archive under `quake-current-20261103`. The archive has 1,210 objects;
the downloaded checksum list and a sampled trace match. The SHA-256 of `SHA256SUMS` is
`a9b3aeb103525fc113b61fb023919f2942501d12d93942aeeac4b9861758307d`.

With the retained output and matching source batches and binaries, run
`tools/experiments/quake_repair_screen.py --check` to repeat the fresh replay.
