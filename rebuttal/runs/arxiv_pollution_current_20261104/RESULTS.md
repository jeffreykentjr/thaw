# Pollution cleanup with current controller instructions

The earlier pollution-cleanup screen was repeated after correcting the
resource-estimate and zero-base-drain instructions. The same 30 development
seeds, two spill sizes, two scripted teams and two sampled timing pools were
used. All 240 episodes completed, and a separate fresh replay checked every
action schedule, score and metrics record. Both pools passed the scripted
reference gate:

| Team | Small spill | Large spill |
| --- | ---: | ---: |
| Observe and clean | 30/30 | 30/30 |
| Leave the spill | 30/30 | 0/30 |

The paired survival interaction was 276.43 ticks for the Luna-derived pool and
280.93 ticks for the Sol-derived pool. This is a current-input compatibility
repeat using the original seeds, not an independent held-out evaluation. The
Sol pool is an allowance-censored historical prefix. No model calls were made,
and the result does not admit model confirmation.

The producer is `archive/pollution-current-20261104`. The simulator SHA-256 was
`ae181887c56226dc9538688b8a7fb84066bc6643a97171365da5cc2f7aab60ec`.
The raw data, simulator, verification log and per-file checksums are archived
under `pollution-current-20261104`. The archive has 1,210 objects; the
downloaded checksum list and a sampled trace match. The SHA-256 of `SHA256SUMS` is
`2ceed5faf5f2d2404787832b73d4dd63005c4c6b4328b48216c4b1cc8b20a601`.

With the retained output and matching source batches and binaries, run
`tools/experiments/pollution_cleanup_screen.py --check` to repeat the fresh replay.
