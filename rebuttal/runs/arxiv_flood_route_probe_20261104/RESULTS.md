# Flooded-route supply: development probe

A short mission places one scientist at an outpost with two reachable
geothermal vents. A scheduled flood closes the preferred vent's route at tick
120; the alternate remains open. The matched control removes only the flood.
On development seeds 42 and 43, a filtered-observation policy chose the open
route and delivered a HeatCell in both worlds. A fixed-route policy tried the
preferred vent and finished partial only in the flood world. Direct headless
playthroughs repeated their action schedules and results, and an actual
fake-provider model-tool playthrough completed and replayed the flooded task.

A separate fake-provider probe sampled the historical Luna-derived and
Sol-derived per-agent timing pools at eight charged ticks per second, with each
scenario seed also used as its sampler seed:

| Timing pool | Flood, aware | Flood, fixed | No flood, aware | No flood, fixed |
| --- | --- | --- | --- | --- |
| Luna-derived | 2 wins | 2 partial | 2 wins | 2 wins |
| Sol-derived | 2 wins | 2 partial | 2 wins | 2 wins |

All sixteen action schedules and non-timing terminal score fields passed fresh
replay. The four arms had matching prompts and first observations before the
flood for each seed and pool. The provider was fake, with no model calls or
model cost. The source pools predate the current prompts; the Sol pool is an
allowance-censored prefix and neither pool separates provider, network and
reasoning time.

This is a two-seed development probe, not a calibrated benchmark or model
result. The fixed policy deliberately does not replan after a refused move.
The [fresh-seed screen](../../../docs/reboot/flood_route_calibration.md) fixes
its gates and failure exit separately.

The source pools were retained in `repel-current-20261104`, under
`rebuttal/runs/arxiv_repel_current_20261104/data/sources/` in the private run
archive. Their SHA-256 values are:

- Luna: `738a9f05b0c19c62457302a73195b2ece1c529dab707617d591a3d6fc2750ad2`
- Sol: `269eddde53f71da6079ed1139c6dc5cf083792f6aa3fb1f9d94762b9633170e8`

The simulator SHA-256 was
`ae181887c56226dc9538688b8a7fb84066bc6643a97171365da5cc2f7aab60ec`.
The episode config SHA-256 was
`b21e81abc496366d28bf369a0258fceb828838edf46ba5644f23773fd990e156`.
From the repository root, with the source pools restored, run:

```sh
.venv/bin/python rebuttal/runs/arxiv_flood_route_probe_20261104/probe.py \
    --sources /path/to/restored/sources --out-dir /tmp/thaw-flood-probe \
    --sim-binary target/debug/thaw-sim --seed 42
```

Use another output directory and `--seed 43` for the second seed. The output
directory must not exist; it receives traces, results and fresh replay checks.
