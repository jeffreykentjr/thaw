# Generated research missions: additional training samples

Ten generated training missions, seeds 101 through 110, completed with the
existing filtered-seat scripted reference. Each used a matched passive control
and a 3,000-tick horizon. The reference reached every research goal within
the declared 2,000-tick budget in all ten missions; the passive control reached
none. The ten generated graphs were distinct. The reference first observed the
goals between ticks 461 and 911; it samples observations every ten ticks, so
those are observation ticks rather than exact completion times.

A second independent execution of the same seeds also passed. Every field in
the two reports matched after excluding wall-clock durations, including the
generated episode and graph hashes, action schedules and terminal outcomes.
This is a repeat execution, not replay of a recorded command schedule. The
[report](report.json) retains the first run's individual actions and results.
No model calls were made.

These are development samples from the training profile. They do not use the
protected held-out set and do not establish a generalization result or admit a
benchmark. The exact producer is retained at tag
`archive/generated-train-check-20261103`. The simulator is the archived binary
with SHA-256 `ae181887c56226dc9538688b8a7fb84066bc6643a97171365da5cc2f7aab60ec`.
Run the local check from that producer with the matching simulator:

```sh
.venv/bin/python tools/evaluate_generated_research.py \
  --sim-binary /path/to/thaw-sim --out /tmp/generated-train.json \
  --profile train --seeds 101,102,103,104,105,106,107,108,109,110 \
  --goal-budget-tick 2000
```

The full-horizon runs are local validation and are not CI jobs.
