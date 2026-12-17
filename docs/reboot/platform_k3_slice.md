# K3 first data registry slice

Status: first implementation slice, 2026-09-27. The built-in version 1 TOML
registry at `thaw-sim/content/registry_v1.toml` declares items, recipes and
building costs for handlers already compiled into the simulator. On
2026-12-17 the registry's plague-only `[[events]]` and `[[conditions]]`
sections and its `[scoring]` section were removed: the plague's resource types
are fixed in code, and a registry can no longer change how an episode is
scored.

## Follow-up: one processing recipe

The built-in version 1 registry now also declares two existing items,
`geothermal_ore` (raw) and `heat_cell` (processed), and the
`geothermal_ore_to_heat_cell` recipe with yield factor `0.8`. The completed
`process` action reads this recipe from the built-in registry. It still calls
the existing `processed_yield_amount` function with the same `f32` factor and
the same quantity, quality, multiplication and rounding order. Processing to
building material and the xenoflora recipe keep their existing compiled paths.

The `items` and `recipes` sections are additive in schema version 1. An old
candidate registry without them still validates. A candidate recipe must use
a unique ID, declare both linked items, convert a registered raw item to a
registered processed item, and provide a finite yield in `(0, 1]`. Recipe
combinations are read from the registry, so creators can offer another route
between existing goods without adding a Rust handler.
The `--check-content-registry` result lists item and recipe IDs. Checking a
candidate does not install it into an existing sim binary; the built-in file is embedded at build time. This slice does not
provide new item types, multi-input recipes, general building behavior,
denizens, or benchmark admission. For a runnable alternate recipe, see
[Processing recipes from content data](registry_processing_recipes.md).

## Follow-up: cryo-crystal processing

The built-in registry also declares the existing `cryo_crystal` raw item and
`cryo_crystal_to_fuel_rod` recipe with its original `0.6` yield factor. The
completed `process` action reads this recipe for cryo crystal, and the filtered
recipe offer reads the same factor when the existing
`params.geothermal_fuel_recipe` choice option is enabled. The standard
episode still uses the original conversion and serialized observations. A
validated local `--content-registry` candidate can change the factor and
produce a different quantity of FuelRod in a live episode. Xenoflora
processing remains compiled.

The same validated registry also declares an opt-in
`cryo_crystal_to_filter_compound` recipe with yield factor `0.35`. It uses the
existing FilterCompound handler and can supply the outpost biofilter or an
extraction depot. A scientist carrying cryo crystal sees the fuel and filter
choices only when recipe choices are enabled; an omitted recipe ID still makes
fuel rods. The paired free episode leaves xenoflora unavailable and shows
filter compound restore an empty biofilter while fuel rods supply power.

## Follow-up: construction materials

The same built-in registry declares the BuildingMaterial cost for the two
existing structures: three for a field station and one for a communication
relay. The build action and the scientist's `can_build` options read the same
entry. A candidate must use one of these two compiled structure IDs, a unique
ID and a positive material cost. A running episode requires both entries.

Each building now also declares its default `duration_ticks` (60 for a field
station, 30 for a communication relay). Ordinary episodes still use their
`params.build_duration_*` values, including fast configurations. A local
`--content-registry` candidate overrides a structure's episode value only
when it sets a positive `duration_ticks` and
`override_episode_duration = true` for that building. Copying the built-in
registry to change costs or scoring leaves episode timing alone; an older
candidate without either field does too. The resolved duration drives the
existing build timer and the registration `params` readout. An explicit
override also adds `duration_ticks` to the acting scientist's
`can_build.buildable` choice. Energy cost, health, placement and repair rules
remain in their existing handlers.

For local development, `thaw-sim --content-registry path/to/registry.toml`
runs an episode with a validated candidate. Changing only the field-station
cost to four changes its live `can_build` readout and the build failure detail
from three to four materials. Setting its duration to two ticks with
`override_episode_duration = true` makes a live build complete in two ticks
and shows two in registration and the seat offer.
An external caller that records the socket session must keep the exact
candidate file with its trace: the episode config alone does not identify
this override. This development switch refuses
`--metrics-path`, `--zmq-spectate`, `--fauna-log` and `--corruption-log`, so it
blocks the simulator's built-in recording outputs. It does not certify the
variant for benchmark use.

## Follow-up: field-station processing slots

The field-station building entry declares `processing_slots = 1`. A validated
development candidate may set 1 through 16 slots; an older candidate without
the field keeps one. Communication relays cannot declare processing slots.
The chosen capacity is installed when a field station finishes construction,
controls how many scientists can process there at once, and remains in a world
snapshot. In a multi-slot candidate, the acting scientist's filtered
`can_process.open_slots` counts the station's currently free slots and omits a
full station. Ordinary episodes retain their existing one-slot behavior and
observation bytes.

`load_episode_config` checks a plague's resource type and affected zones, and
a recovery criterion's resource type, against the three resource types the
compiled plague supports and the episode map. A bad plague value that
previously failed only when it fired fails when the config loads.

Content authors can check a candidate file without starting an episode:

```
thaw-sim --check-content-registry path/to/registry.toml
```

The command returns a JSON object with `schema_version` and the item, recipe
and building IDs, or exits nonzero with a diagnostic. Checking a candidate
file does not install it.
