# Processing recipes from content data

A content registry can offer a new processing route between Thaw's existing
goods. This example lets a scientist turn CryoCrystal into HeatCells, alongside
the built-in FuelRod and FilterCompound routes. It also includes a blend recipe
that turns CryoCrystal and XenofloraSample into FilterCompound.

Run the existing development episode with the example registry:

```sh
cargo run -p thaw-sim -- \
  --config episodes/processing_yield_research_dev.toml \
  --content-registry thaw-sim/content/registry_recipe_options.toml
```

The episode enables recipe choices and has GeothermalOre, CryoCrystal and
Xenoflora at the station. Its 3000-tick duration leaves time to try the choices
and their research bonus. Crystal with quality 1 produces two FilterCompound
units through the normal filter recipe. After funding the thermal research
with a HeatCell deposit, it produces three.

A client can send the recipe ID
`cryo_crystal_to_heat_cell` in its Process action to choose the single-input
route. To make the blend, carry one XenofloraSample for every CryoCrystal in
the selected slot and send `cryo_xenoflora_to_filter_compound`. Extra ingredients
stay in inventory while processing runs and are consumed only when it completes.
If a Process action omits its recipe ID, the episode's existing default
conversion still applies.

To add a route, declare its items in `items` and add a `recipes` entry with a
unique ID, a raw input, a processed output, and a yield factor in `(0, 1]`.
Optional `additional_inputs` lists any number of other raw goods and their
quantity per unit of primary input, using each good's registry ID. The Process
offer reports those requirements with the same item labels used in inventory,
so clients can display them directly. The simulator validates the recipe and
includes its requirements in each scientist's processing choices. A creator
can combine the existing GeothermalOre, CryoCrystal, and XenofloraSample goods;
introducing new item types or processing effects still requires simulator code.

For a validated registry summary without starting an episode, run:

```sh
cargo run -p thaw-sim -- --check-content-registry \
  thaw-sim/content/registry_recipe_options.toml
```
