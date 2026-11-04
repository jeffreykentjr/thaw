# Flood recovery development

The same-vent supply mission completed through the fake model-tool interface
on seeds 42 and 43 under both historical sampled-delay pools. The recovery
policy attempted the waypoint after the flood, observed a failed-precondition
result, sent the vent destination, and delivered a HeatCell. The fixed policy
stopped after its refused move; both policies completed in the no-flood world.
On seed 43, passive controls made no useful commands and did not win in either
world. All 20 episodes replayed their command schedules and terminal scores.
The initial observations and prompts matched before the flood in each pool.

These are development samples, not a model result. The task relies on the
simulator's automatic pathfinder after the controller changes its destination.
The fixed policy deliberately does not replan. The
[fresh-seed screen](../../../docs/reboot/flood_recovery_calibration.md) declares
its minimum effect and failure exit separately.

A separate manual-clock probe changed only this episode's flood to route 0 at
tick 5 for 40 ticks (seed 42). After departing at tick 1 the scientist was on
route 0 at progress 0.4 when closure produced `failed_precondition`. A command
to return to zone 0 failed and left the scientist at the same progress. After
reopening, a new return command advanced along the route toward its original
endpoint. This is the documented route-commitment rule; the calibrated task closes
routes ahead of a scientist already at the junction.

Reproduce with a matching simulator from the repository root:

```sh
THAW_SIM_BINARY=/path/to/thaw-sim .venv/bin/python \
    rebuttal/runs/arxiv_flood_recovery_dev_20261104/occupied_route_probe.py
```
