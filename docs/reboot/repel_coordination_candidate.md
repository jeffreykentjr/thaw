# Coordinated repel candidate

These development missions ask three scientists to repel a leviathan at the
outpost. The creature appears at tick 200 and stays until tick 900 unless
repelled. Every scientist starts at the outpost; the task tests a shared action
window, not navigation, discovery, communication or survival benefit. The two
configs differ only in whether one or three distinct contributors are required
within 240 ticks. Each contributing action takes 30 ticks.

The coordinated reference reacts to its own visible repel offer. The solo
reference sends only scientist 0. A short development probe under one sampled
delay source completed all four combinations: both references repelled the
one-contributor creature, and only the coordinated team repelled the
three-contributor creature. In that probe the fauna log recorded scientists
0, 1 and 2 as the successful contributors. The later
[reference screen](../../rebuttal/runs/arxiv_repel_coordination_20261103/RESULTS.md)
passed its matched scripted gate; it is not evidence of model performance.

Run the local full-episode proofs with a built matching simulator:

```
THAW_SIM_BINARY=target/debug/thaw-sim .venv/bin/python -m pytest -q -m local_validation \
  tools/experiments/test_repel_coordination_winnability.py
```

The proofs verify the logged distinct contributors and exact episode replay.
They are deliberately excluded from CI. The [reference screen plan](../../rebuttal/runs/arxiv_repel_coordination_20261103/README.md)
uses fresh matched seeds, both sampled timing pools, a predeclared effect and
holding gate, and an independent audit of completed contributions. Passing it
does not calibrate all wildlife or admit model confirmation.
