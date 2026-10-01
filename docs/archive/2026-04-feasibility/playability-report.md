# Thaw Static Playability Report

> SUPERSEDED. Archived 2026-09-23. A static report on the March and April configs, which now live in `episodes/old/`. Current conditions are certified by exhaustive schedules in `episodes/schedules/` and checked by the determinism witness (`tools/engine/witness.py`).

Analyzed 24 episode TOMLs with the `static-v2` feasibility model.

This report is deterministic and structural: it computes obvious necessary blockers from config arithmetic, thaw timing, deterministic disasters, energy bounds, and corruption bounds. It does not simulate runs.
`feasible` means no modeled blocker was forced before horizon. Zero-demand horizons are broken out separately below, and unsupported mechanics are reported as `marginal` rather than counted as proven feasible.

## Summary

| Verdict | Count |
| --- | ---: |
| Infeasible | 0 |
| Marginal | 0 |
| Feasible | 24 |
| Feasible with positive demand | 24 |
| Feasible with zero forced demand | 0 |

## All Configs

| Path | Verdict | Binding | Max Agents | Max Slots |
| --- | --- | --- | ---: | ---: |
| `~/Documents/scratch/thaw-experiments/episodes/baseline.toml` | `feasible` | `none` | `3.55` | `0.04` |
| `~/Documents/scratch/thaw-experiments/episodes/corruption_onset.toml` | `feasible` | `none` | `3.10` | `0.07` |
| `~/Documents/scratch/thaw-experiments/episodes/flood_cascade.toml` | `feasible` | `none` | `1.92` | `0.02` |
| `~/Documents/scratch/thaw-experiments/episodes/full_gauntlet.toml` | `feasible` | `none` | `3.47` | `0.04` |
| `~/Documents/scratch/thaw-experiments/episodes/late_game_crisis.toml` | `feasible` | `none` | `1.43` | `0.01` |
| `~/Documents/scratch/thaw-experiments/episodes/or_biosphere_surge.toml` | `feasible` | `none` | `3.40` | `0.31` |
| `~/Documents/scratch/thaw-experiments/episodes/or_flood_cascade.toml` | `feasible` | `none` | `3.50` | `0.31` |
| `~/Documents/scratch/thaw-experiments/episodes/or_human.toml` | `feasible` | `none` | `1.28` | `0.19` |
| `~/Documents/scratch/thaw-experiments/episodes/or_no_disaster.toml` | `feasible` | `none` | `3.40` | `0.31` |
| `~/Documents/scratch/thaw-experiments/episodes/or_predator_surge.toml` | `feasible` | `none` | `3.40` | `0.31` |
| `~/Documents/scratch/thaw-experiments/episodes/or_resource_boom.toml` | `feasible` | `none` | `3.39` | `0.31` |
| `~/Documents/scratch/thaw-experiments/episodes/or_single_plague.toml` | `feasible` | `none` | `3.26` | `0.31` |
| `~/Documents/scratch/thaw-experiments/episodes/or_standard.toml` | `feasible` | `none` | `3.26` | `0.31` |
| `~/Documents/scratch/thaw-experiments/episodes/or_standard_16agent.toml` | `feasible` | `none` | `9.00` | `0.86` |
| `~/Documents/scratch/thaw-experiments/episodes/or_standard_8agent.toml` | `feasible` | `none` | `5.15` | `0.49` |
| `~/Documents/scratch/thaw-experiments/episodes/or_trust_inference.toml` | `feasible` | `none` | `3.40` | `0.31` |
| `~/Documents/scratch/thaw-experiments/episodes/single_plague.toml` | `feasible` | `none` | `2.50` | `0.03` |
| `~/Documents/scratch/thaw-experiments/episodes/standard.toml` | `feasible` | `none` | `3.20` | `0.04` |
| `~/Documents/scratch/thaw-experiments/episodes/trust_inference.toml` | `feasible` | `none` | `2.39` | `0.05` |
| `~/Documents/scratch/thaw-experiments/episodes/validation.toml` | `feasible` | `none` | `0.25` | `0.07` |
| `~/Documents/scratch/thaw-experiments/episodes/validation_corruption.toml` | `feasible` | `none` | `1.49` | `0.05` |
| `~/Documents/scratch/thaw-experiments/episodes/validation_drain.toml` | `feasible` | `none` | `1.18` | `0.08` |
| `~/Documents/scratch/thaw-experiments/episodes/validation_energy.toml` | `feasible` | `none` | `0.51` | `0.01` |
| `~/Documents/scratch/thaw-experiments/episodes/validation_extraction.toml` | `feasible` | `none` | `0.28` | `0.18` |

## Per-Config Detail

### `~/Documents/scratch/thaw-experiments/episodes/baseline.toml`

- Verdict: `feasible`
- Binding constraint: `none`
- Max total steady-state agents: `3.55` / `4`
- Max total processing slots: `0.04` / `2`
- Positive modeled demand before horizon: `True`
- Phase timeline: 0:biofilter resources first accessible; 0:power resources first accessible; 0:thermal resources first accessible; 18000:cryo crystal access ends
- `thermal`: required `12.6`, supply upper `52.0`, first deposit `2061`, max steady agents `1.12`
  candidate `config:0`: cycle nominal `2061`, cycle effective `2508`, yield/cycle `3`, energy cost `69.62`
  horizon allocation: config:0=12.6u/0.66ae
- `power`: required `8.5`, supply upper `19.0`, first deposit `2061`, max steady agents `1.34`
  candidate `config:1`: cycle nominal `2061`, cycle effective `2503`, yield/cycle `2`, energy cost `68.96`
  horizon allocation: config:1=8.5u/0.67ae
- `biofilter`: required `4.4`, supply upper `27.0`, first deposit `2226`, max steady agents `1.09`
  candidate `config:2`: cycle nominal `2226`, cycle effective `2709`, yield/cycle `2`, energy cost `74.87`
  horizon allocation: config:2=4.4u/0.38ae
- Corruption budget: net exposure/cycle `0.00`, cycles before onset `n/a`, team cycles before onset `n/a`, required cycles `2.19`, structural_timer=`False`
- Note: power: energy recharge assumes the outpost thermal system remains online
- Note: biofilter: energy recharge assumes the outpost thermal system remains online

### `~/Documents/scratch/thaw-experiments/episodes/corruption_onset.toml`

- Verdict: `feasible`
- Binding constraint: `none`
- Max total steady-state agents: `3.10` / `4`
- Max total processing slots: `0.07` / `2`
- Positive modeled demand before horizon: `True`
- Phase timeline: 0:biofilter resources first accessible; 0:power resources first accessible; 0:thermal resources first accessible; 3000:cryo crystal access ends
- `thermal`: required `6.2`, supply upper `60.0`, first deposit `261`, max steady agents `1.48`
  candidate `config:0`: cycle nominal `261`, cycle effective `1277`, yield/cycle `4`, energy cost `8.72`
  horizon allocation: config:0=6.2u/0.72ae
- `power`: required `2.5`, supply upper `38.0`, first deposit `313`, max steady agents `1.63`
  candidate `config:1`: cycle nominal `313`, cycle effective `1462`, yield/cycle `3`, energy cost `9.83`
  horizon allocation: config:1=2.5u/0.46ae
- `biofilter`: required `0.0`, supply upper `37.0`, first deposit `304`, max steady agents `0.00`
- Note: power: energy recharge assumes the outpost thermal system remains online

### `~/Documents/scratch/thaw-experiments/episodes/flood_cascade.toml`

- Verdict: `feasible`
- Binding constraint: `none`
- Max total steady-state agents: `1.92` / `4`
- Max total processing slots: `0.02` / `2`
- Positive modeled demand before horizon: `True`
- Phase timeline: 0:biofilter resources first accessible; 0:power resources first accessible; 0:thermal resources first accessible; 5000:disaster 0: flood; 9000:cryo crystal access ends; 9000:disaster 1: flood; 13000:disaster 2: flood; 18000:cryo crystal access ends
- `thermal`: required `6.1`, supply upper `147.0`, first deposit `2061`, max steady agents `0.93`
  candidate `config:3`: cycle nominal `2061`, cycle effective `2509`, yield/cycle `4`, energy cost `69.78`
  horizon allocation: config:3=6.1u/0.24ae
- `power`: required `1.7`, supply upper `79.0`, first deposit `2061`, max steady agents `0.99`
  candidate `config:4`: cycle nominal `2061`, cycle effective `2503`, yield/cycle `3`, energy cost `68.96`
  horizon allocation: config:4=1.7u/0.09ae
- `biofilter`: required `0.0`, supply upper `93.0`, first deposit `2061`, max steady agents `0.00`
- Note: power: energy recharge assumes the outpost thermal system remains online

### `~/Documents/scratch/thaw-experiments/episodes/full_gauntlet.toml`

- Verdict: `feasible`
- Binding constraint: `none`
- Max total steady-state agents: `3.47` / `4`
- Max total processing slots: `0.04` / `2`
- Positive modeled demand before horizon: `True`
- Phase timeline: 0:biofilter resources first accessible; 0:power resources first accessible; 0:thermal resources first accessible; 3000:disaster 0: predator_surge; 6000:cryo crystal access ends; 6000:disaster 1: plague; 9000:disaster 2: flood; 12000:disaster 3: biosphere_surge
- `thermal`: required `39.3`, supply upper `123.0`, first deposit `2061`, max steady agents `0.99`
  candidate `config:3`: cycle nominal `2061`, cycle effective `2510`, yield/cycle `4`, energy cost `69.95`
  horizon allocation: config:3=39.3u/0.73ae
- `power`: required `21.9`, supply upper `54.0`, first deposit `2061`, max steady agents `1.35`
  candidate `config:4`: cycle nominal `2061`, cycle effective `2504`, yield/cycle `2`, energy cost `69.12`
  horizon allocation: config:4=21.9u/0.81ae
- `biofilter`: required `15.6`, supply upper `77.0`, first deposit `2687`, max steady agents `1.13`
  candidate `plague_xenoflora:1:2`: cycle nominal `2061`, cycle effective `2506`, yield/cycle `2`, energy cost `69.29`
  horizon allocation: plague_xenoflora:1:2=15.6u/0.70ae
- Corruption budget: net exposure/cycle `0.50`, cycles before onset `15.00`, team cycles before onset `10.51`, required cycles `7.81`, structural_timer=`False`
- Note: power: energy recharge assumes the outpost thermal system remains online
- Note: biofilter: energy recharge assumes the outpost thermal system remains online
- Note: biofilter: resource_boom:5:3: energy-infeasible
- Note: biofilter: resource_boom:5:4: energy-infeasible

### `~/Documents/scratch/thaw-experiments/episodes/late_game_crisis.toml`

- Verdict: `feasible`
- Binding constraint: `none`
- Max total steady-state agents: `1.43` / `4`
- Max total processing slots: `0.01` / `2`
- Positive modeled demand before horizon: `True`
- Phase timeline: 0:biofilter resources first accessible; 0:cryo crystal access ends; 0:thermal resources first accessible; 1:disaster 0: biosphere_surge
- `thermal`: required `0.0`, supply upper `91.0`, first deposit `2061`, max steady agents `0.00`
- `power`: required `0.0`, supply upper `0.0`, first deposit `n/a`, max steady agents `0.00`
- `biofilter`: required `0.9`, supply upper `164.0`, first deposit `2687`, max steady agents `1.43`
  candidate `config:2`: cycle nominal `2687`, cycle effective `3277`, yield/cycle `4`, energy cost `90.49`
  horizon allocation: config:2=0.9u/0.05ae
- Corruption budget: net exposure/cycle `0.00`, cycles before onset `n/a`, team cycles before onset `n/a`, required cycles `0.24`, structural_timer=`False`
- Note: power: config:1: energy-infeasible
- Note: biofilter: energy recharge assumes the outpost thermal system remains online

### `~/Documents/scratch/thaw-experiments/episodes/or_biosphere_surge.toml`

- Verdict: `feasible`
- Binding constraint: `none`
- Max total steady-state agents: `3.40` / `4`
- Max total processing slots: `0.31` / `2`
- Positive modeled demand before horizon: `True`
- Phase timeline: 0:biofilter resources first accessible; 0:power resources first accessible; 0:thermal resources first accessible; 6000:disaster 0: biosphere_surge; 36000:cryo crystal access ends
- `thermal`: required `436.7`, supply upper `606.0`, first deposit `261`, max steady agents `1.09`
  candidate `config:0`: cycle nominal `261`, cycle effective `290`, yield/cycle `4`, energy cost `8.72`
  horizon allocation: config:0=303.0u/0.61ae; config:3=133.7u/0.30ae
- `power`: required `350.6`, supply upper `577.0`, first deposit `313`, max steady agents `1.46`
  candidate `config:1`: cycle nominal `313`, cycle effective `350`, yield/cycle `3`, energy cost `9.83`
  horizon allocation: config:1=227.0u/0.74ae; config:4=123.6u/0.40ae
- `biofilter`: required `264.5`, supply upper `601.0`, first deposit `304`, max steady agents `0.85`
  candidate `config:5`: cycle nominal `304`, cycle effective `340`, yield/cycle `4`, energy cost `9.67`
  horizon allocation: config:5=264.5u/0.63ae
- Corruption budget: net exposure/cycle `0.00`, cycles before onset `n/a`, team cycles before onset `n/a`, required cycles `66.12`, structural_timer=`False`
- Note: power: energy recharge assumes the outpost thermal system remains online
- Note: biofilter: energy recharge assumes the outpost thermal system remains online

### `~/Documents/scratch/thaw-experiments/episodes/or_flood_cascade.toml`

- Verdict: `feasible`
- Binding constraint: `none`
- Max total steady-state agents: `3.50` / `4`
- Max total processing slots: `0.31` / `2`
- Positive modeled demand before horizon: `True`
- Phase timeline: 0:biofilter resources first accessible; 0:power resources first accessible; 0:thermal resources first accessible; 500:disaster 0: flood; 1000:disaster 1: flood; 1500:disaster 2: flood; 36000:cryo crystal access ends
- `thermal`: required `436.7`, supply upper `530.0`, first deposit `261`, max steady agents `1.19`
  candidate `config:4`: cycle nominal `287`, cycle effective `318`, yield/cycle `4`, energy cost `8.93`
  horizon allocation: config:4=148.0u/0.33ae; config:3=288.7u/0.65ae
- `power`: required `350.6`, supply upper `577.0`, first deposit `313`, max steady agents `1.46`
  candidate `config:1`: cycle nominal `313`, cycle effective `350`, yield/cycle `3`, energy cost `9.83`
  horizon allocation: config:1=227.0u/0.74ae; config:5=123.6u/0.40ae
- `biofilter`: required `264.5`, supply upper `601.0`, first deposit `304`, max steady agents `0.85`
  candidate `config:6`: cycle nominal `304`, cycle effective `340`, yield/cycle `4`, energy cost `9.67`
  horizon allocation: config:6=264.5u/0.63ae
- Corruption budget: net exposure/cycle `0.00`, cycles before onset `n/a`, team cycles before onset `n/a`, required cycles `66.12`, structural_timer=`False`
- Note: power: energy recharge assumes the outpost thermal system remains online
- Note: biofilter: energy recharge assumes the outpost thermal system remains online

### `~/Documents/scratch/thaw-experiments/episodes/or_human.toml`

- Verdict: `feasible`
- Binding constraint: `none`
- Max total steady-state agents: `1.28` / `4`
- Max total processing slots: `0.19` / `2`
- Positive modeled demand before horizon: `True`
- Phase timeline: 0:biofilter resources first accessible; 0:power resources first accessible; 0:thermal resources first accessible; 24600:disaster 2: resource_boom; 30000:disaster 1: plague; 33600:disaster 0: predator_surge; 36000:cryo crystal access ends
- `thermal`: required `140.8`, supply upper `148.0`, first deposit `46`, max steady agents `0.11`
  candidate `config:0`: cycle nominal `46`, cycle effective `46`, yield/cycle `3`, energy cost `0.81`
  horizon allocation: config:0=11.0u/0.00ae; config:1=85.0u/0.23ae; config:4=44.8u/0.12ae
- `power`: required `100.7`, supply upper `343.0`, first deposit `261`, max steady agents `0.60`
  candidate `config:5`: cycle nominal `261`, cycle effective `286`, yield/cycle `3`, energy cost `8.06`
  horizon allocation: config:5=100.7u/0.27ae
- `biofilter`: required `60.6`, supply upper `111.0`, first deposit `304`, max steady agents `0.57`
  candidate `config:3`: cycle nominal `304`, cycle effective `341`, yield/cycle `3`, energy cost `9.84`
  horizon allocation: config:3=60.6u/0.19ae
- Corruption budget: net exposure/cycle `0.00`, cycles before onset `n/a`, team cycles before onset `n/a`, required cycles `20.19`, structural_timer=`False`
- Note: power: energy recharge assumes the outpost thermal system remains online
- Note: power: resource_boom:2:2: energy-infeasible
- Note: biofilter: energy recharge assumes the outpost thermal system remains online
- Note: biofilter: plague_xenoflora:1:4: energy-infeasible

### `~/Documents/scratch/thaw-experiments/episodes/or_no_disaster.toml`

- Verdict: `feasible`
- Binding constraint: `none`
- Max total steady-state agents: `3.40` / `4`
- Max total processing slots: `0.31` / `2`
- Positive modeled demand before horizon: `True`
- Phase timeline: 0:biofilter resources first accessible; 0:power resources first accessible; 0:thermal resources first accessible; 36000:cryo crystal access ends
- `thermal`: required `436.7`, supply upper `606.0`, first deposit `261`, max steady agents `1.09`
  candidate `config:0`: cycle nominal `261`, cycle effective `290`, yield/cycle `4`, energy cost `8.72`
  horizon allocation: config:0=303.0u/0.61ae; config:3=133.7u/0.30ae
- `power`: required `350.6`, supply upper `577.0`, first deposit `313`, max steady agents `1.46`
  candidate `config:1`: cycle nominal `313`, cycle effective `350`, yield/cycle `3`, energy cost `9.83`
  horizon allocation: config:1=227.0u/0.74ae; config:4=123.6u/0.40ae
- `biofilter`: required `264.5`, supply upper `601.0`, first deposit `304`, max steady agents `0.85`
  candidate `config:5`: cycle nominal `304`, cycle effective `340`, yield/cycle `4`, energy cost `9.67`
  horizon allocation: config:5=264.5u/0.63ae
- Corruption budget: net exposure/cycle `0.00`, cycles before onset `n/a`, team cycles before onset `n/a`, required cycles `66.12`, structural_timer=`False`
- Note: power: energy recharge assumes the outpost thermal system remains online
- Note: biofilter: energy recharge assumes the outpost thermal system remains online

### `~/Documents/scratch/thaw-experiments/episodes/or_predator_surge.toml`

- Verdict: `feasible`
- Binding constraint: `none`
- Max total steady-state agents: `3.40` / `4`
- Max total processing slots: `0.31` / `2`
- Positive modeled demand before horizon: `True`
- Phase timeline: 0:biofilter resources first accessible; 0:power resources first accessible; 0:thermal resources first accessible; 8000:disaster 0: predator_surge; 36000:cryo crystal access ends
- `thermal`: required `436.7`, supply upper `606.0`, first deposit `261`, max steady agents `1.09`
  candidate `config:0`: cycle nominal `261`, cycle effective `290`, yield/cycle `4`, energy cost `8.72`
  horizon allocation: config:0=303.0u/0.61ae; config:3=133.7u/0.30ae
- `power`: required `350.6`, supply upper `577.0`, first deposit `313`, max steady agents `1.46`
  candidate `config:1`: cycle nominal `313`, cycle effective `350`, yield/cycle `3`, energy cost `9.83`
  horizon allocation: config:1=227.0u/0.74ae; config:4=123.6u/0.40ae
- `biofilter`: required `264.5`, supply upper `601.0`, first deposit `304`, max steady agents `0.85`
  candidate `config:5`: cycle nominal `304`, cycle effective `340`, yield/cycle `4`, energy cost `9.67`
  horizon allocation: config:5=264.5u/0.63ae
- Corruption budget: net exposure/cycle `0.00`, cycles before onset `n/a`, team cycles before onset `n/a`, required cycles `66.12`, structural_timer=`False`
- Note: power: energy recharge assumes the outpost thermal system remains online
- Note: biofilter: energy recharge assumes the outpost thermal system remains online

### `~/Documents/scratch/thaw-experiments/episodes/or_resource_boom.toml`

- Verdict: `feasible`
- Binding constraint: `none`
- Max total steady-state agents: `3.39` / `4`
- Max total processing slots: `0.31` / `2`
- Positive modeled demand before horizon: `True`
- Phase timeline: 0:biofilter resources first accessible; 0:power resources first accessible; 0:thermal resources first accessible; 6000:disaster 0: resource_boom; 36000:cryo crystal access ends
- `thermal`: required `436.7`, supply upper `750.0`, first deposit `261`, max steady agents `1.08`
  candidate `config:0`: cycle nominal `261`, cycle effective `290`, yield/cycle `4`, energy cost `8.72`
  horizon allocation: config:0=303.0u/0.61ae; config:3=133.7u/0.30ae
- `power`: required `350.6`, supply upper `577.0`, first deposit `313`, max steady agents `1.46`
  candidate `config:1`: cycle nominal `313`, cycle effective `350`, yield/cycle `3`, energy cost `9.83`
  horizon allocation: config:1=227.0u/0.74ae; config:4=123.6u/0.40ae
- `biofilter`: required `264.5`, supply upper `601.0`, first deposit `304`, max steady agents `0.85`
  candidate `config:5`: cycle nominal `304`, cycle effective `340`, yield/cycle `4`, energy cost `9.67`
  horizon allocation: config:5=264.5u/0.63ae
- Corruption budget: net exposure/cycle `0.00`, cycles before onset `n/a`, team cycles before onset `n/a`, required cycles `66.12`, structural_timer=`False`
- Note: power: energy recharge assumes the outpost thermal system remains online
- Note: biofilter: energy recharge assumes the outpost thermal system remains online

### `~/Documents/scratch/thaw-experiments/episodes/or_single_plague.toml`

- Verdict: `feasible`
- Binding constraint: `none`
- Max total steady-state agents: `3.26` / `4`
- Max total processing slots: `0.31` / `2`
- Positive modeled demand before horizon: `True`
- Phase timeline: 0:biofilter resources first accessible; 0:power resources first accessible; 0:thermal resources first accessible; 10000:cryo crystal access ends; 10000:disaster 0: plague; 36000:cryo crystal access ends
- `thermal`: required `436.7`, supply upper `606.0`, first deposit `261`, max steady agents `1.09`
  candidate `config:0`: cycle nominal `261`, cycle effective `290`, yield/cycle `4`, energy cost `8.72`
  horizon allocation: config:0=303.0u/0.61ae; config:3=133.7u/0.30ae
- `power`: required `350.6`, supply upper `675.0`, first deposit `287`, max steady agents `1.32`
  candidate `config:6`: cycle nominal `287`, cycle effective `318`, yield/cycle `3`, energy cost `8.93`
  horizon allocation: config:6=350.6u/1.04ae
- `biofilter`: required `264.5`, supply upper `624.0`, first deposit `304`, max steady agents `0.85`
  candidate `config:5`: cycle nominal `304`, cycle effective `340`, yield/cycle `4`, energy cost `9.67`
  horizon allocation: config:5=264.5u/0.63ae
- Corruption budget: net exposure/cycle `0.00`, cycles before onset `n/a`, team cycles before onset `n/a`, required cycles `66.12`, structural_timer=`False`
- Note: power: energy recharge assumes the outpost thermal system remains online
- Note: biofilter: energy recharge assumes the outpost thermal system remains online
- Note: biofilter: plague_xenoflora:0:2: energy-infeasible

### `~/Documents/scratch/thaw-experiments/episodes/or_standard.toml`

- Verdict: `feasible`
- Binding constraint: `none`
- Max total steady-state agents: `3.26` / `4`
- Max total processing slots: `0.31` / `2`
- Positive modeled demand before horizon: `True`
- Phase timeline: 0:biofilter resources first accessible; 0:power resources first accessible; 0:thermal resources first accessible; 1200:cryo crystal access ends; 1200:disaster 1: plague; 8000:disaster 0: predator_surge; 36000:cryo crystal access ends
- `thermal`: required `436.7`, supply upper `606.0`, first deposit `261`, max steady agents `1.09`
  candidate `config:0`: cycle nominal `261`, cycle effective `290`, yield/cycle `4`, energy cost `8.72`
  horizon allocation: config:0=303.0u/0.61ae; config:3=133.7u/0.30ae
- `power`: required `350.6`, supply upper `570.0`, first deposit `287`, max steady agents `1.32`
  candidate `config:6`: cycle nominal `287`, cycle effective `318`, yield/cycle `3`, energy cost `8.93`
  horizon allocation: config:6=350.6u/1.04ae
- `biofilter`: required `264.5`, supply upper `629.0`, first deposit `304`, max steady agents `0.85`
  candidate `config:5`: cycle nominal `304`, cycle effective `340`, yield/cycle `4`, energy cost `9.67`
  horizon allocation: config:5=264.5u/0.63ae
- Corruption budget: net exposure/cycle `0.00`, cycles before onset `n/a`, team cycles before onset `n/a`, required cycles `66.12`, structural_timer=`False`
- Note: power: energy recharge assumes the outpost thermal system remains online
- Note: biofilter: energy recharge assumes the outpost thermal system remains online

### `~/Documents/scratch/thaw-experiments/episodes/or_standard_16agent.toml`

- Verdict: `feasible`
- Binding constraint: `none`
- Max total steady-state agents: `9.00` / `16`
- Max total processing slots: `0.86` / `8`
- Positive modeled demand before horizon: `True`
- Phase timeline: 0:biofilter resources first accessible; 0:power resources first accessible; 0:thermal resources first accessible; 1200:cryo crystal access ends; 1200:disaster 1: plague; 8000:disaster 0: predator_surge; 36000:cryo crystal access ends
- `thermal`: required `1377.5`, supply upper `2424.0`, first deposit `261`, max steady agents `3.05`
  candidate `config:0`: cycle nominal `261`, cycle effective `290`, yield/cycle `4`, energy cost `8.72`
  horizon allocation: config:0=303.0u/0.61ae; config:3=303.0u/0.69ae; config:4=303.0u/2.92ae; config:8=303.0u/2.92ae; config:7=165.5u/1.64ae
- `power`: required `1113.6`, supply upper `2280.0`, first deposit `287`, max steady agents `3.66`
  candidate `config:24`: cycle nominal `287`, cycle effective `318`, yield/cycle `3`, energy cost `8.93`
  horizon allocation: config:24=411.0u/1.22ae; config:25=411.0u/5.40ae; config:26=291.6u/3.83ae
- `biofilter`: required `849.8`, supply upper `2516.0`, first deposit `304`, max steady agents `2.29`
  candidate `config:20`: cycle nominal `304`, cycle effective `340`, yield/cycle `4`, energy cost `9.67`
  horizon allocation: config:20=336.0u/0.80ae; config:2=265.0u/0.63ae; plague_xenoflora:1:2=28.0u/0.14ae; config:21=220.8u/2.21ae
- Corruption budget: net exposure/cycle `0.00`, cycles before onset `n/a`, team cycles before onset `n/a`, required cycles `219.45`, structural_timer=`False`
- Note: power: energy recharge assumes the outpost thermal system remains online
- Note: biofilter: energy recharge assumes the outpost thermal system remains online

### `~/Documents/scratch/thaw-experiments/episodes/or_standard_8agent.toml`

- Verdict: `feasible`
- Binding constraint: `none`
- Max total steady-state agents: `5.15` / `8`
- Max total processing slots: `0.49` / `4`
- Positive modeled demand before horizon: `True`
- Phase timeline: 0:biofilter resources first accessible; 0:power resources first accessible; 0:thermal resources first accessible; 1200:cryo crystal access ends; 1200:disaster 1: plague; 8000:disaster 0: predator_surge; 36000:cryo crystal access ends
- `thermal`: required `736.4`, supply upper `1212.0`, first deposit `261`, max steady agents `1.74`
  candidate `config:0`: cycle nominal `261`, cycle effective `290`, yield/cycle `4`, energy cost `8.72`
  horizon allocation: config:0=303.0u/0.61ae; config:3=303.0u/0.69ae; config:4=130.4u/1.26ae
- `power`: required `579.6`, supply upper `1140.0`, first deposit `287`, max steady agents `2.07`
  candidate `config:12`: cycle nominal `287`, cycle effective `318`, yield/cycle `3`, energy cost `8.93`
  horizon allocation: config:12=411.0u/1.22ae; config:13=168.6u/2.21ae
- `biofilter`: required `448.9`, supply upper `1258.0`, first deposit `304`, max steady agents `1.34`
  candidate `config:10`: cycle nominal `304`, cycle effective `340`, yield/cycle `4`, energy cost `9.67`
  horizon allocation: config:10=336.0u/0.80ae; config:2=112.9u/0.27ae
- Corruption budget: net exposure/cycle `0.00`, cycles before onset `n/a`, team cycles before onset `n/a`, required cycles `112.22`, structural_timer=`False`
- Note: power: energy recharge assumes the outpost thermal system remains online
- Note: biofilter: energy recharge assumes the outpost thermal system remains online

### `~/Documents/scratch/thaw-experiments/episodes/or_trust_inference.toml`

- Verdict: `feasible`
- Binding constraint: `none`
- Max total steady-state agents: `3.40` / `4`
- Max total processing slots: `0.31` / `2`
- Positive modeled demand before horizon: `True`
- Phase timeline: 0:biofilter resources first accessible; 0:power resources first accessible; 0:thermal resources first accessible; 1:disaster 0: biosphere_surge; 36000:cryo crystal access ends
- `thermal`: required `439.6`, supply upper `606.0`, first deposit `261`, max steady agents `1.09`
  candidate `config:0`: cycle nominal `261`, cycle effective `290`, yield/cycle `4`, energy cost `8.72`
  horizon allocation: config:0=303.0u/0.61ae; config:3=136.6u/0.31ae
- `power`: required `353.0`, supply upper `577.0`, first deposit `313`, max steady agents `1.46`
  candidate `config:1`: cycle nominal `313`, cycle effective `350`, yield/cycle `3`, energy cost `9.83`
  horizon allocation: config:1=227.0u/0.74ae; config:4=126.0u/0.41ae
- `biofilter`: required `266.4`, supply upper `601.0`, first deposit `304`, max steady agents `0.85`
  candidate `config:5`: cycle nominal `304`, cycle effective `340`, yield/cycle `4`, energy cost `9.67`
  horizon allocation: config:5=266.4u/0.63ae
- Corruption budget: net exposure/cycle `0.00`, cycles before onset `n/a`, team cycles before onset `n/a`, required cycles `66.60`, structural_timer=`False`
- Note: power: energy recharge assumes the outpost thermal system remains online
- Note: biofilter: energy recharge assumes the outpost thermal system remains online

### `~/Documents/scratch/thaw-experiments/episodes/single_plague.toml`

- Verdict: `feasible`
- Binding constraint: `none`
- Max total steady-state agents: `2.50` / `4`
- Max total processing slots: `0.03` / `2`
- Positive modeled demand before horizon: `True`
- Phase timeline: 0:biofilter resources first accessible; 0:power resources first accessible; 0:thermal resources first accessible; 7000:cryo crystal access ends; 7000:disaster 0: plague; 18000:cryo crystal access ends
- `thermal`: required `6.1`, supply upper `83.0`, first deposit `2061`, max steady agents `0.92`
  candidate `config:0`: cycle nominal `2061`, cycle effective `2508`, yield/cycle `4`, energy cost `69.62`
  horizon allocation: config:0=6.1u/0.24ae
- `power`: required `1.7`, supply upper `69.0`, first deposit `2061`, max steady agents `1.58`
  candidate `config:3`: cycle nominal `2226`, cycle effective `2707`, yield/cycle `2`, energy cost `74.54`
  horizon allocation: config:3=1.7u/0.14ae
- `biofilter`: required `0.0`, supply upper `67.0`, first deposit `2226`, max steady agents `0.00`
- Note: power: energy recharge assumes the outpost thermal system remains online

### `~/Documents/scratch/thaw-experiments/episodes/standard.toml`

- Verdict: `feasible`
- Binding constraint: `none`
- Max total steady-state agents: `3.20` / `4`
- Max total processing slots: `0.04` / `2`
- Positive modeled demand before horizon: `True`
- Phase timeline: 0:biofilter resources first accessible; 0:power resources first accessible; 0:thermal resources first accessible; 6000:disaster 0: predator_surge; 12000:cryo crystal access ends; 12000:disaster 1: plague; 18000:disaster 2: resource_boom; 36000:cryo crystal access ends
- `thermal`: required `30.8`, supply upper `123.0`, first deposit `2061`, max steady agents `0.94`
  candidate `config:3`: cycle nominal `2061`, cycle effective `2510`, yield/cycle `4`, energy cost `69.95`
  horizon allocation: config:3=30.8u/0.57ae
- `power`: required `13.7`, supply upper `46.0`, first deposit `2061`, max steady agents `1.22`
  candidate `config:4`: cycle nominal `2061`, cycle effective `2504`, yield/cycle `2`, energy cost `69.12`
  horizon allocation: config:4=13.7u/0.51ae
- `biofilter`: required `8.8`, supply upper `84.0`, first deposit `2687`, max steady agents `1.03`
  candidate `config:2`: cycle nominal `2687`, cycle effective `3277`, yield/cycle `2`, energy cost `90.49`
  horizon allocation: config:2=8.8u/0.43ae
- Corruption budget: net exposure/cycle `0.00`, cycles before onset `n/a`, team cycles before onset `n/a`, required cycles `4.41`, structural_timer=`False`
- Note: power: energy recharge assumes the outpost thermal system remains online
- Note: biofilter: energy recharge assumes the outpost thermal system remains online

### `~/Documents/scratch/thaw-experiments/episodes/trust_inference.toml`

- Verdict: `feasible`
- Binding constraint: `none`
- Max total steady-state agents: `2.39` / `4`
- Max total processing slots: `0.05` / `2`
- Positive modeled demand before horizon: `True`
- Phase timeline: 0:biofilter resources first accessible; 0:power resources first accessible; 0:thermal resources first accessible; 1:disaster 0: biosphere_surge; 6000:cryo crystal access ends
- `thermal`: required `4.9`, supply upper `119.0`, first deposit `261`, max steady agents `1.05`
  candidate `config:0`: cycle nominal `261`, cycle effective `1277`, yield/cycle `4`, energy cost `8.72`
  horizon allocation: config:0=4.9u/0.27ae
- `power`: required `2.1`, supply upper `46.0`, first deposit `313`, max steady agents `1.34`
  candidate `config:1`: cycle nominal `313`, cycle effective `1462`, yield/cycle `3`, energy cost `9.83`
  horizon allocation: config:1=2.1u/0.18ae
- `biofilter`: required `0.0`, supply upper `45.0`, first deposit `304`, max steady agents `0.00`
- Note: power: energy recharge assumes the outpost thermal system remains online

### `~/Documents/scratch/thaw-experiments/episodes/validation.toml`

- Verdict: `feasible`
- Binding constraint: `none`
- Max total steady-state agents: `0.25` / `2`
- Max total processing slots: `0.07` / `2`
- Positive modeled demand before horizon: `True`
- Phase timeline: 0:biofilter resources first accessible; 0:power resources first accessible; 0:thermal resources first accessible; 3000:cryo crystal access ends
- `thermal`: required `6.4`, supply upper `95.0`, first deposit `46`, max steady agents `0.13`
  candidate `config:0`: cycle nominal `46`, cycle effective `113`, yield/cycle `4`, energy cost `0.81`
  horizon allocation: config:0=6.4u/0.06ae
- `power`: required `1.8`, supply upper `54.0`, first deposit `46`, max steady agents `0.12`
  candidate `config:2`: cycle nominal `46`, cycle effective `113`, yield/cycle `3`, energy cost `0.81`
  horizon allocation: config:2=1.8u/0.02ae
- `biofilter`: required `0.0`, supply upper `50.0`, first deposit `1204`, max steady agents `0.00`
- Note: power: energy recharge assumes the outpost thermal system remains online

### `~/Documents/scratch/thaw-experiments/episodes/validation_corruption.toml`

- Verdict: `feasible`
- Binding constraint: `none`
- Max total steady-state agents: `1.49` / `2`
- Max total processing slots: `0.05` / `2`
- Positive modeled demand before horizon: `True`
- Phase timeline: 0:biofilter resources first accessible; 0:power resources first accessible; 0:thermal resources first accessible; 5000:cryo crystal access ends
- `thermal`: required `8.4`, supply upper `58.0`, first deposit `346`, max steady agents `1.41`
  candidate `config:0`: cycle nominal `346`, cycle effective `1710`, yield/cycle `4`, energy cost `11.62`
  horizon allocation: config:0=8.4u/0.78ae
- `power`: required `0.5`, supply upper `41.0`, first deposit `46`, max steady agents `0.08`
  candidate `config:1`: cycle nominal `46`, cycle effective `113`, yield/cycle `3`, energy cost `0.81`
  horizon allocation: config:1=0.5u/0.00ae
- `biofilter`: required `0.0`, supply upper `39.0`, first deposit `346`, max steady agents `0.00`
- Note: power: energy recharge assumes the outpost thermal system remains online

### `~/Documents/scratch/thaw-experiments/episodes/validation_drain.toml`

- Verdict: `feasible`
- Binding constraint: `none`
- Max total steady-state agents: `1.18` / `2`
- Max total processing slots: `0.08` / `2`
- Positive modeled demand before horizon: `True`
- Phase timeline: 0:biofilter resources first accessible; 0:power resources first accessible; 0:thermal resources first accessible; 10000:cryo crystal access ends
- `thermal`: required `23.4`, supply upper `172.0`, first deposit `46`, max steady agents `0.04`
  candidate `config:0`: cycle nominal `46`, cycle effective `46`, yield/cycle `4`, energy cost `0.81`
  horizon allocation: config:0=23.4u/0.03ae
- `power`: required `15.9`, supply upper `114.0`, first deposit `46`, max steady agents `0.05`
  candidate `config:2`: cycle nominal `46`, cycle effective `46`, yield/cycle `3`, energy cost `0.81`
  horizon allocation: config:2=15.9u/0.02ae
- `biofilter`: required `8.4`, supply upper `110.0`, first deposit `1204`, max steady agents `1.09`
  candidate `config:3`: cycle nominal `1204`, cycle effective `1449`, yield/cycle `3`, energy cost `40.12`
  horizon allocation: config:3=8.4u/0.46ae
- Corruption budget: net exposure/cycle `0.19`, cycles before onset `42.00`, team cycles before onset `19.46`, required cycles `2.81`, structural_timer=`False`
- Note: biofilter: energy recharge assumes the outpost thermal system remains online

### `~/Documents/scratch/thaw-experiments/episodes/validation_energy.toml`

- Verdict: `feasible`
- Binding constraint: `none`
- Max total steady-state agents: `0.51` / `2`
- Max total processing slots: `0.01` / `2`
- Positive modeled demand before horizon: `True`
- Phase timeline: 0:thermal resources first accessible
- `thermal`: required `52.0`, supply upper `184.0`, first deposit `346`, max steady agents `0.51`
  candidate `config:0`: cycle nominal `346`, cycle effective `1710`, yield/cycle `4`, energy cost `11.62`
  horizon allocation: config:0=52.0u/0.45ae
- `power`: required `0.0`, supply upper `0.0`, first deposit `n/a`, max steady agents `0.00`
- `biofilter`: required `0.0`, supply upper `0.0`, first deposit `n/a`, max steady agents `0.00`

### `~/Documents/scratch/thaw-experiments/episodes/validation_extraction.toml`

- Verdict: `feasible`
- Binding constraint: `none`
- Max total steady-state agents: `0.28` / `2`
- Max total processing slots: `0.18` / `2`
- Positive modeled demand before horizon: `True`
- Phase timeline: 0:biofilter resources first accessible; 0:power resources first accessible; 0:thermal resources first accessible; 500:cryo crystal access ends
- `thermal`: required `3.0`, supply upper `20.0`, first deposit `46`, max steady agents `0.00`
  candidate `config:0`: cycle nominal `46`, cycle effective `46`, yield/cycle `4`, energy cost `0.81`
  horizon allocation: config:0=3.0u/0.08ae
- `power`: required `3.0`, supply upper `26.0`, first deposit `46`, max steady agents `0.00`
  candidate `config:1`: cycle nominal `46`, cycle effective `46`, yield/cycle `3`, energy cost `0.81`
  horizon allocation: config:1=3.0u/0.10ae
- `biofilter`: required `3.0`, supply upper `27.0`, first deposit `46`, max steady agents `0.00`
  candidate `config:2`: cycle nominal `46`, cycle effective `46`, yield/cycle `3`, energy cost `0.81`
  horizon allocation: config:2=3.0u/0.10ae
- Corruption budget: net exposure/cycle `0.00`, cycles before onset `n/a`, team cycles before onset `n/a`, required cycles `1.00`, structural_timer=`False`
- Extraction coupling: agent_equivalents `0.28` / `2`, processing_slots `0.18` / `2`, completion_supported=`True`
