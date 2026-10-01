# Public two-stage supply task

`tools/g3_two_stage_recipe.py` generates a short, opt-in research and supply
episode from `episodes/level0_1x.toml`. Even seeds require a HeatCell delivery;
odd seeds require a FilterCompound delivery. That first successful outpost
deposit unlocks the geothermal ore to FuelRod recipe. The scientist must then
gather fresh GeothermalOre, process a FuelRod with the unlocked recipe, and
deposit it into the outpost's Power subsystem before tick 20.

The verifier replays submitted wire actions in the live simulator. It accepts
only ordered, successful gather, process, and deposit outcomes with observed
inventory and buffer changes and the research commit event. Its public
reference completes both variants; the same episodes with passive scientists
are rejected. The reference and passive control can be run for either variant:

```sh
THAW_SIM_BINARY=target/debug/thaw-sim .venv/bin/python \
  tools/g3_two_stage_recipe.py --sim-binary target/debug/thaw-sim --seed 0
THAW_SIM_BINARY=target/debug/thaw-sim .venv/bin/python \
  tools/g3_two_stage_recipe.py --sim-binary target/debug/thaw-sim --seed 1
```

Pass a JSON list of `{ "tick", "seat", "action" }` rows with `--actions` to
score another policy's schedule. These are public development variants with
one local map, two first-delivery choices, and a scripted reference. They do
not establish general solvability, difficulty calibration, or benchmark
admission. The task uses existing filtered recipe choices and research events;
the default episode and its wire format are unchanged.

`tools/g3_catalog_two_stage.py` provides a numeric catalog policy for both
public seed variants. It selects the required Gather, Process, and Deposit
rows from scientist zero's masked observation, waiting on Continue while work
is active. It reconstructs only selected rows as wire actions for the unchanged
verifier. For example:

```sh
THAW_SIM_BINARY=target/debug/thaw-sim .venv/bin/python \
  tools/g3_catalog_two_stage.py --sim-binary target/debug/thaw-sim --seed 1
```

The command also runs a matched passive control. This policy knows the public
task's two first-delivery goals and single local layout; it is a development
example, not a general research or supply planner.
