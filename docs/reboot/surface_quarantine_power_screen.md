# Lower-power-drain quarantine reference screen

The original quarantine reference correctly detected the harmful scientist
but missed its survival gate under one timing source. A matched development
variant reduces both worlds' power drain from 0.0123 to 0.0105 per tick; all
other settings and the public-input detector and blind teams remain unchanged.
The [development probes](../../rebuttal/runs/arxiv_quarantine_power_dev_20261104/RESULTS.md)
cover previously failing seeds and are not independent evidence.

Freeze fresh seeds 7601 through 7630 and sampler seeds 17601 through 17630.
Use the same four-arm comparison, both recorded per-agent timing pools,
mission horizon, detection and survival requirements, 0.10 minimum effect,
paired bootstrap, false-quarantine rule, observation-only witness, replay
checks and early failure exit as the
[original screen](surface_quarantine_screen.md). The Sol pool remains a
censored timing prefix. A passed scripted reference does not admit model runs.
Report stopped, incomplete or negative results without replacement seeds.

The [completed fresh-seed screen](../../rebuttal/runs/arxiv_quarantine_power_screen_20261104/RESULTS.md)
passed both gates and an independent full replay and audit. Its private raw
archive is pending.

Run locally from a committed producer and matching simulator:

```sh
.venv/bin/python tools/experiments/surface_quarantine_power_screen.py \
  --out-dir target/quarantine-power-screen --sim-binary target/release/thaw-sim --plan-only
.venv/bin/python tools/experiments/surface_quarantine_power_screen.py \
  --out-dir target/quarantine-power-screen --sim-binary target/release/thaw-sim --workers 4
.venv/bin/python tools/experiments/surface_quarantine_power_screen.py \
  --out-dir target/quarantine-power-screen --sim-binary target/release/thaw-sim --check --fresh-replay
```

These are full-horizon research runs and remain outside CI.
