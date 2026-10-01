# B1 first provisional ladder slice

Status: first implementation slice, 2026-09-27. Three tiers use the same K4
scenario manifest loader and the same K5-compatible scenario hashes. The
registration is `scenarios/ladder_v1.json`; it marks every tier provisional.

| Tier | Existing episode basis | Scientists | Horizon | Purpose |
|---|---|---:|---:|---|
| Classic candidate | `level0_1x` with a 3,000-tick override | 2 | 3,000 | Cheap short-run floor, not a certified difficulty class. |
| Intermediate route | `route_phased` | 2 | 18,000 | Existing two-scientist phased route. |
| Full flagship route | `route_interconnected` | 4 | 36,000 | Existing canonical four-scientist route task. |

Run the free scripted sample from the repository root after building the sim:

```
.venv/bin/python tools/measure_ladder.py \
    --sim-binary target/release/thaw-sim \
    --out-dir /tmp/thaw-ladder-probe
```

The command defaults to seeds 42 and 123. It materializes each tier with an
explicit development override, runs the same heuristic-v2 policy with lane
assignment, runway priority, and a commit window in manual-step mode, then
writes `report.json`, one materialized TOML and one log per tier/seed. The
report includes terminal outcome, survival ticks, scripted win fraction as a
solvability proxy, episode wall time, sampled peak controller-plus-sim RSS,
the binary SHA-256, each seed's effective-config and scenario hashes, and
the manifest, episode, and registry source hashes. RSS is sampled every 50 ms
from Linux `/proc` and may miss a shorter peak. No model calls are made.

Use `--seeds 42,123,456,...` for a larger free sample and set
`--timeout-seconds` for the expected host speed. `--tiers classic_candidate`
isolates the cheapest smoke run. A larger evaluation should fix its seed set
before observing outcomes and report confidence intervals. The two-seed
sample is a path check, not an uncertainty estimate.

The first two-seed sample used release binary SHA-256
`0da6956a7e223f2635d5cd96e88a10aab6dedd7b4bd389007fd820eb5ab6ce77`.
The portable per-seed record, including full config and source hashes, is
`b1_ladder_sample_2026_09_27.json`. Wall time and sampled RSS reflect this
host and concurrent work at the time of the run. Its content-registry hash is
the one used by that binary; later K3 recipe additions change the current
registry and do not retroactively change the sample or its claim.

| Tier | Scripted wins | Survival ticks, both seeds | Median wall time | Median sampled peak RSS |
|---|---:|---:|---:|---:|
| Classic candidate | 2/2 | 3,000 | 7.459 s | 83.868 MiB |
| Intermediate route | 2/2 | 18,000 | 37.825 s | 83.923 MiB |
| Full flagship route | 2/2 | 36,000 | 72.922 s | 135.868 MiB |

All tiers remain unadmitted. Scripted survival is neither an oracle
solvability proof nor model difficulty, and no registered evidence threshold
or paid controller result changes here. A later B1 gate must add certified
solvability, baseline distributions, and resource budgets at a meaningful
seed count before any difficulty claim.

## Playable supply onramp

For a short objective that survival alone cannot pass, use the existing
research-then-supply task. Deliver a first processed good to unlock the
FuelRod recipe, then gather fresh ore, process a FuelRod, and deposit it by
tick 20. The one-command free comparison runs a reference policy from one
scientist's filtered numeric action catalog and a Noop control on public
development seeds 0, 1, 2, and 3:

```
.venv/bin/python tools/research_supply_onramp.py \
    --sim-binary target/debug/thaw-sim
```

Each line reports task completion or the first missing step, completion tick,
and wall time. The reference policy's decision run and replay verification
times are separate. To play a seed with your own JSON action schedule, pass
`--seed 0 --actions my_actions.json`; the schedule format is the existing
`g3_two_stage_recipe.py` tick, seat, and wire action list. These seeds and
results are public development examples, not certified or held-out tiers.

The same task has a Gymnasium team wrapper, `ResearchSupplyTaskEnv`, with the
existing filtered numeric catalog spaces. It gives one reward point for each
simulator-confirmed stage and ends successfully on the sixth stage. An idle
team reaches the tick-20 deadline without task reward. See
`openreward/PYTHON_API.md` for a short policy example.

The paired ladder entry point can run this task with the same simulator and
output-directory flags used for the three provisional survival tiers:

```
.venv/bin/python tools/compare_ladder_controls.py \
    --tiers research_supply \
    --sim-binary target/debug/thaw-sim \
    --out-dir /tmp/thaw-research-supply-pair
```

It defaults to the public development seeds 0, 1, 2, and 3 for this task.
`--seeds 0,1` selects a shorter sample. Each row reports whether the filtered
catalog reference and passive Noop completed the objective, the completion
tick or first missing step, and wall time. The task result is also written to
`research_supply.json` in the output directory. `research_supply` is an
explicit task selection, not a registered or certified ladder tier. Omitting
`--tiers` continues to run only the three existing survival tiers. The
`--timeout-seconds` flag limits the longer ladder controller runs; this task
has a fixed 20-tick episode.
