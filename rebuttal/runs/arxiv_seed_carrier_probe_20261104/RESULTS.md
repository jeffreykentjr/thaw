# Seed-carrier supply: sampled-delay development probe

Two development seeds (42 and 43) were tested with a waiting policy and a
simple give-up policy, in worlds with and without the carrier. Both policies
use the filtered model-tool observation. The give-up policy stops trying when
its first observation has no gather offer. The waiting policy observes until a
resource is offered, then gathers, processes and deposits. Each of the sixteen
cases uses the scenario seed as its sampler seed and one controlled scientist.
For each seed and timing pool, the four arms had matching initial prompts and
first observations before the carrier arrived.

| Sampled timing pool | Carrier, wait | Carrier, give up | No carrier, wait | No carrier, give up |
| --- | --- | --- | --- | --- |
| Luna-derived | 2 wins | 2 partial | 2 partial | 2 partial |
| Sol-derived | 2 wins | 2 partial | 2 partial | 2 partial |

All sixteen action schedules and terminal scores passed fresh replay, excluding
timing-derived score fields. On seed 42, the waiting policy's gather, process
and deposit commands landed at ticks 140, 163 and 190 in the Luna-derived case,
and 136, 153 and 185 in the Sol-derived case. On seed 43, they landed at ticks
150, 171 and 227, and 133, 149 and 172, respectively. The fake provider made
no model calls; its token counts do not measure model cost.

This is a two-seed feasibility probe, not a calibrated task, held-out result or
model admission. The give-up policy is deliberately simple. The historical
Sol pool is an allowance-censored prefix, and neither pool separates provider,
network and reasoning delays. The scenario and sampler seeds are the same in
all cases, but policies may consume different numbers of sampled delays.

The source pools were retained in `repel-current-20261104`, under
`rebuttal/runs/arxiv_repel_current_20261104/data/sources/` in the private run
archive. Their SHA-256 values are:

- Luna: `738a9f05b0c19c62457302a73195b2ece1c529dab707617d591a3d6fc2750ad2`
- Sol: `269eddde53f71da6079ed1139c6dc5cf083792f6aa3fb1f9d94762b9633170e8`

The simulator SHA-256 was
`ae181887c56226dc9538688b8a7fb84066bc6643a97171365da5cc2f7aab60ec`.
The episode config SHA-256 was
`e6bb3ba3fdbee4073fd420997a7bef07c64b4b118584bfade8ce0048c6aeb2e1`.
From the repository root, with the source pools restored, rerun the free probe:

```sh
.venv/bin/python rebuttal/runs/arxiv_seed_carrier_probe_20261104/probe.py \
    --sources /path/to/restored/sources \
    --out-dir /tmp/thaw-carrier-probe \
    --sim-binary target/debug/thaw-sim --seed 42
```

Use a separate output directory and `--seed 43` for the second seed. The output
directory must not already exist. It receives the action traces,
terminal results and replay checks for inspection; it is not a released dataset.
