# Scripted controls on the proposed recovery-pilot seeds

The pilot proposal selected seeds 7401 through 7405 and requires scripted
recovery, fixed-waypoint and passive controls on the same seeds. These are
control references, not model outcomes and not a new held-out benchmark. Do
not tune the model inputs or reference policies on these results; a redesign
uses new evaluation seeds.

The sampled-clock control runs the [frozen recovery probe](../arxiv_flood_recovery_dev_20261104/probe.py)
for each seed using the same Luna and Sol per-agent pools as the thirty-seed
screen. It checks matched initial prompts and views and replays every result.
That run completed before the measured-clock controls specified below.

For the measured-clock check, run all five seeds, two regional model labels,
two worlds and three policies: 60 fake-provider episodes. Each response has a
250 ms synthetic delay and advances the real measured clock at eight ticks per
second, using the current model-tool interface and no model calls. Use the
recovery probe's existing policies without changes. The simulator hash is
`ae181887c56226dc9538688b8a7fb84066bc6643a97171365da5cc2f7aab60ec`.
Every episode must have a pre-flood first view, complete terminal score,
reconciled clock accounting and fresh score replay. First observations must
expose the same pre-flood task state used by these policies: scientist
location and inventory, visible route states, mission progress and action
offers. Exact observation ticks and noisy resource estimates may differ
because actual elapsed time is measured. The policies do not use those
resource estimates to choose their recovery commands.

For each timing source, model label and world, require recovery to win all
five seeds, fixed-waypoint to win all five without the flood, and passive to
win none. The paired interaction in mission win must be at least 0.5 per
model label. Missing or invalid evidence makes the check incomplete; a valid
failed control prevents launching the proposed pilot on that setting. The five
seeds do not quantify generalization or model performance. The synthetic
measured clock is not hosted inference latency and does not replace the
paired sampled-latency control in a primary model result.

```sh
.venv/bin/python rebuttal/runs/arxiv_recovery_pilot_controls_20261104/measure.py \
    --out-dir /path/to/new/output --sim-binary /path/to/matching/thaw-sim --workers 12
```

## Release-build compatibility repeat

Before any paid pilot, repeat these same seeds and reference policies with a
fresh release build from the same simulator source. First replay every
recorded debug-build action schedule and score against that release build.
Then rerun the 60 sampled and 60 synthetic measured controls with the same
inputs and thresholds. Compare the sampled runs' prompts, tool schemas,
action schedules, per-turn observations and scores to the debug reference;
measured runs have real clock jitter and are compared by their declared
controls and public decision evidence. A mismatch or missing evidence keeps
the release compatibility check open. These repeats reuse the same seeds and
are not independent model or generalization evidence.
