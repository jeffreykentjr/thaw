# Quake repair development candidate

The original 600-tick quake-repair example succeeds under a synthetic two-tick
model delay, but a first development probe failed to repair under both sampled
historical per-agent timing pools: the quake arrives at tick 570 and leaves only
30 ticks for detection and a 20-tick repair. Those results are development
probes, not a model test.

The revised paired scenarios extend the horizon to 800 ticks and start two
independently scheduled scientists. Scientist 0 has the construction and
repair role; scientist 1 observes. Both references build the relay from the
initial resources, and only the repair-aware reference responds to a visible
damaged-structure offer. The worlds differ only by the scheduled quake.

An eight-cell development probe with fresh seed 9004 and sampler seed 19004
used both historical sampled timing pools. Under each pool, the repair-aware
reference won both worlds, the ignore-repair reference won without the quake
and ended partial with it. First prompts and first seat observations matched
across the four arms within each pool, and every action schedule passed replay.
The probe used the corrected simulator in which one Build or Repair command
completes once. Earlier development probes used the previous simulator and are
not comparable evidence for the corrected action semantics.

The local command was `.venv/bin/python target/quake-fixed-sampled-probe.py`,
using `target/quake-action-correctness/debug/thaw-sim`, fake responses, and
the prepared per-agent Luna and Sol pools. Its traces and replay outputs are
under `target/quake-fixed-sampled-probe/` in the main checkout. The script and
sample are local development artifacts, not a released dataset.

This is a candidate, not a calibrated benchmark or a model result. A future
reference screen needs fresh matched seeds, a declared minimum effect and
holding gate, actual visible damage followed by a completed repair, a naive
control, sampled-clock accounting, independent raw audit and full replay. No
model confirmation follows from these examples. The Sol delay source is an
allowance-censored prefix, not a full-episode latency distribution.
