# Episode-defined foraging species

An episode can define several named wildlife species that share Thaw's built-in
foraging behavior. Give each species an ID, choose one built-in raw resource as
its diet, and set how quickly it eats, senses food, and moves. A species can
also grow its population after consecutive feeding ticks, with a cap that
includes its scheduled animals.

Try the mechanic example from the repository root:

```sh
cargo run --bin thaw-sim -- --config episodes/authored_forager_species_dev.toml
```

In the example, `patch_grazer` eats Xenoflora and can reproduce up to three
animals. `ore_mite` eats geothermal ore and moves faster. The species ID is
shown as `fauna_type` in observations, and the same ID appears in scheduled
spawn records. Both species use the same compiled foraging behavior; this
configuration does not let an episode author write new animal logic. The
viewer uses its generic grazer marker for species without their own art.
Supported diets are Xenoflora, geothermal ore, and cryo crystal.

Define species under `[[fauna.forager_species]]` and select one in a scheduled
forager entry:

```toml
[[fauna.forager_species]]
id = "ore_mite"
resource_type = "geothermal_ore"
consumption_per_tick = 0.75
perception_range = 100.0
speed_multiplier = 1.25

[[fauna.schedule]]
kind = "forager"
species_id = "ore_mite"
zone = 0
at_tick = 1
```

IDs use lowercase letters, digits, and underscores, must be unique within an
episode, and cannot reuse a built-in wildlife name. Each scheduled species
needs a matching definition. Existing
`[fauna.forager]` settings and schedules without `species_id` remain the
original Xenoflora forager.

This example demonstrates a mechanic and has no mission victory objective.
The species use the ordinary deterministic foraging loop and need no random
draws. Species identity survives snapshots and restore.

A short fake-provider check exercises the model observation path. It sees both
species, their different resource consumption and a birth when they are in
sight. With limited sight, neither the animals nor their feeding and birth
events reach the controller. This checks the interface and visibility boundary,
not a calibrated wildlife task or model performance.

The [carrier-restored supply candidate](forager_carrier_calibration.md) adds
an authored forager to a delivery mission. Its development probe checks a
prompt gathering policy against a delayed policy with and without the forager.
That sample is not a calibrated benchmark or a model result.
