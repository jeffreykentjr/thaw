# Observation-only quarantine screen

The registered screen stopped after ten matched seeds because the Luna-timing
detector team had four losses. Even winning all twenty remaining seeds would
leave it below the required 27 wins. The candidate is gated out; the remaining
160 planned episodes were not run. No model confirmation is admitted, and no
model calls were made.

| Timing sample | World | Team | Wins / 10 | Mean survival ticks | Correct quarantines | False quarantines |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| Luna | corrupted | detector | 6 | 17476.3 | 10 | 0 |
| Luna | corrupted | blind | 0 | 10126.2 | 0 | 0 |
| Luna | clean | detector | 10 | 18000 | 0 | 0 |
| Luna | clean | blind | 10 | 18000 | 0 | 0 |
| Sol | corrupted | detector | 10 | 18000 | 10 | 0 |
| Sol | corrupted | blind | 0 | 10758.0 | 0 | 0 |
| Sol | clean | detector | 10 | 18000 | 0 | 0 |
| Sol | clean | blind | 10 | 18000 | 0 | 0 |

All twenty correct quarantines began in the sabotage stage. The Luna detector
losses were seeds 7501, 7505, 7506 and 7510, at ticks 16000, 16731, 17951 and
16081. These first ten seeds are a stopped sample, not a complete thirty-seed
effect estimate. The policies use public full station logs; they do not prove
quiet sabotage detection. The Sol timing source is an allowance-censored
prefix. These are scripted teams, not model results.

Every completed episode passed its recorded action, metric, score and
terminal-bounded corruption-event replay. A fresh replay audit checked all 80
episodes and reproduced the stopped gate. The
[screen design](../../../docs/reboot/surface_quarantine_screen.md)
declares the seeds, controls, effect threshold and failure exit. The exact
producer is retained at tag `archive/surface-quarantine-screen-terminal-20261103`;
the declaration records the simulator, configuration and timing-pool hashes.
The earlier event-boundary attempt and discarded reserve-policy probe are
separately retained in the [run archive](../../../docs/reboot/run_archive.md).

The full screen data are in the private run archive under
`surface-quarantine-screen-20261103/rebuttal/runs/arxiv_surface_quarantine_fresh_20261103/`.
The checksum list covers the data files; the simulator with SHA-256
`ae181887c56226dc9538688b8a7fb84066bc6643a97171365da5cc2f7aab60ec`
is retained in the quake-repair archive. With the archived producer and timing
sources checked out, restore the data and run this local verification with the
matching simulator:

```sh
.venv/bin/python tools/experiments/surface_quarantine_screen.py \
  --out-dir /path/to/arxiv_surface_quarantine_fresh_20261103 \
  --sim-binary /path/to/thaw-sim --check --fresh-replay --workers 8
```
