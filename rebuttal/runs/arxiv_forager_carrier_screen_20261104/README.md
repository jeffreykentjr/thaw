# Forager supply-window scripted screen

The design, seeds, timing sources, primary outcome, minimum effect, uncertainty
rule and failure exit are frozen in the [calibration card](../../../docs/reboot/forager_carrier_calibration.md).
The completed screen and restored-archive checks are in [RESULTS.md](RESULTS.md).
This runner uses the recorded filtered-observation policies and checks each
first view, command replay and terminal score before summarizing. It records a
complete but unsuccessful contrast as gated out; missing or invalid evidence is
incomplete. It makes no model calls and does not authorize model confirmation.

With the two archived timing-source pool files restored, run from the repository
root on the committed producer:

```sh
.venv/bin/python rebuttal/runs/arxiv_forager_carrier_screen_20261104/run.py \
    --sources /path/to/restored/sources \
    --out-dir /path/to/new/output \
    --sim-binary /path/to/restored/data/thaw-sim --workers 6
```

The runner refuses mismatched frozen inputs or uncommitted producer changes.
The output directory must not exist. Its per-seed logs, traces, results and
fresh replay checks are local research evidence, not CI fixtures.
