# Flooded-route supply scripted screen

The design, seeds, timing sources, primary outcome, minimum effect, uncertainty
rule and failure exit are frozen in the [calibration card](../../../docs/reboot/flood_route_calibration.md).
The runner checks the first view, command replay and terminal score before
summarizing. It records a complete but unsuccessful contrast as gated out;
missing or invalid evidence is incomplete. It makes no model calls and does not
authorize model confirmation.

With the two archived source pool files restored, run from the repository root
on the committed producer:

```sh
.venv/bin/python rebuttal/runs/arxiv_flood_route_screen_20261104/run.py \
    --sources /path/to/restored/sources --out-dir /path/to/new/output \
    --sim-binary /path/to/matching/thaw-sim --workers 6
```

The runner refuses mismatched frozen inputs or uncommitted producer changes.
The output directory must not exist. Its traces and fresh replay checks are
local research evidence, not CI fixtures.
