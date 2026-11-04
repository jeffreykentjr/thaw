# Fogged source reporting with current controller instructions

The earlier fogged source-sighting screen was repeated after correcting the
resource-estimate instructions. The same 30 development seeds, two source
locations, two scripted teams and two sampled timing pools were used. All
240 episodes completed, and a separate fresh replay checked every action
schedule, score and metrics record. Both pools passed the scripted gate:

| Team | Source in zone 1 | Source in zone 2 |
| --- | ---: | ---: |
| Scout reports, receiver follows | 30/30 | 30/30 |
| Silent scout, receiver guesses zone 1 | 30/30 | 0/30 |

The paired success interaction was 1.0 in each pool. The reporting trace gate
requires a sighting before the send, a delivered report, and a receiver move
after observing it. The silent control uses a fixed guess, so the result does
not show that communication is generally necessary. This is a current-input
compatibility repeat using the original seeds, not a held-out evaluation. The
Sol pool is an allowance-censored historical prefix. No model calls were made,
and the result does not admit model confirmation.

The producer is `archive/fog-current-20261104`. The simulator SHA-256 was
`ae181887c56226dc9538688b8a7fb84066bc6643a97171365da5cc2f7aab60ec`.
The raw data, simulator, verification log and per-file checksums are archived
under `fog-current-20261104`. The archive has 1,210 objects; the downloaded
checksum list and a sampled trace match. The SHA-256 of `SHA256SUMS` is
`244a9a05aeeb6ca1afcd6f9b58ba8a72dff171e59373467cebdaaffbc2fe330c`.

With the retained output and matching source batches and binaries, run
`tools/experiments/fog_sighting_screen.py --check` to repeat the fresh replay.
