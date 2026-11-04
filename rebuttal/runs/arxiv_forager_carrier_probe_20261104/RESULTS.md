# Carrier-restored supply with a forager: development probe

An authored forager consumes the patch replenished by a seed carrier. With no
scientist actions on seed 42, the patch was empty before the animals arrived,
had four units at tick 122, and was empty again by tick 350. Removing only the
forager schedule entry left the replenished stock available later.

A fake-provider probe used the actual model tools and sampled the historical
Luna-derived and Sol-derived per-agent timing pools. It compared a policy that
gathers when an offer appears with the same policy delayed until tick 400, in
worlds with and without the forager. Each combination was run on development
seeds 42 and 43, with the same value used for the sampler seed.

| Timing pool | Forager, prompt | Forager, delayed | No forager, prompt | No forager, delayed |
| --- | --- | --- | --- | --- |
| Luna-derived | 2 wins | 2 partial | 2 wins | 2 wins |
| Sol-derived | 2 wins | 2 partial | 2 wins | 2 wins |

All sixteen episodes had matching first prompts and observations within each
seed and pool before tick 120. Every recorded action schedule and non-timing
terminal score passed fresh replay. The provider was fake; there were no model
calls, and synthetic token counts are not model costs.

This small development sample selected a candidate for the separately frozen
[fresh-seed calibration](../../../docs/reboot/forager_carrier_calibration.md).
It is not a held-out evaluation or model result. The delayed policy is a simple
fixed-timing control; the Sol source is an allowance-censored historical prefix.
Neither source separates provider, network and reasoning time.

The source pools were retained in `repel-current-20261104`, under
`rebuttal/runs/arxiv_repel_current_20261104/data/sources/` in the private run
archive. Their SHA-256 values are:

- Luna: `738a9f05b0c19c62457302a73195b2ece1c529dab707617d591a3d6fc2750ad2`
- Sol: `269eddde53f71da6079ed1139c6dc5cf083792f6aa3fb1f9d94762b9633170e8`

The simulator SHA-256 was
`ae181887c56226dc9538688b8a7fb84066bc6643a97171365da5cc2f7aab60ec`.
The episode config SHA-256 was
`2f2b5d3f0dc2a2169c24d01521a27a126f786b26f893843a0700e85e7342c200`.
From the repository root, with the source pools restored, run:

```sh
.venv/bin/python rebuttal/runs/arxiv_forager_carrier_probe_20261104/probe.py \
    --sources /path/to/restored/sources \
    --out-dir /tmp/thaw-forager-probe \
    --sim-binary target/debug/thaw-sim --seed 42
```

Use another output directory and `--seed 43` for the second seed. The output
directory must not exist; it receives traces, results and fresh replay checks.
