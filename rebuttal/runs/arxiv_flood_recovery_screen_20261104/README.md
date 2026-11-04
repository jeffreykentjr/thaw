# Flooded-waypoint recovery screen

The [calibration card](../../../docs/reboot/flood_recovery_calibration.md)
freezes the mission, policies, seeds, timing pools, minimum effect and failure
exit. This free runner uses the model-tool interface with a fake provider and
replays each episode. It does not authorize model confirmation.

```sh
.venv/bin/python rebuttal/runs/arxiv_flood_recovery_screen_20261104/run.py \
    --sources /path/to/timing/pools --out-dir /path/to/new/output \
    --sim-binary /path/to/matching/thaw-sim --workers 6
```

The output directory must not exist. Full episodes stay local and are not CI
fixtures.
