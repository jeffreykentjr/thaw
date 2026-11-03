# Add custom materials and recipes

The content registry can add a harvestable raw good and a processed product
without adding a Rust enum variant or a per-material action handler. Episode
data places the raw good in the world; the registry declares its name and a
recipe; the normal Gather and Process actions carry out the supply chain.

Custom registries support metrics, wildlife and corruption logs, and spectator
output. For model controllers, pass the registry through `THAW_SIM_EXTRA_ARGS`
and enable `--economy-tools` to select its recipes. Add `--world-details` for
mission and research progress, and `--infrastructure-tools` for construction.
The runner saves the loaded registry and Lua script text in its trace. Command
replay uses those saved rules even if the original files change or disappear.

Run the short Obsidian-to-Ceramic example from the repository root:

```sh
cargo run --bin thaw-sim -- \
    --config episodes/custom_material_economy_dev.toml \
    --content-registry thaw-sim/content/registry_custom_materials.toml
```

The example starts with an Obsidian deposit beside the outpost. Gather it, then
choose the `obsidian_to_ceramic` recipe from the Process action. The inventory
uses the stable IDs `obsidian` and `ceramic`; observations show the recipe's
display name, Ceramic. Custom recipes appear even when the legacy
`geothermal_fuel_recipe` option is off; that option still controls alternate
recipes for built-in goods. To see Ceramic used as a mission target, run the
[delivery example](../../episodes/custom_material_delivery_dev.toml) with the
same registry:

```sh
cargo run --bin thaw-sim -- \
    --config episodes/custom_material_delivery_dev.toml \
    --content-registry thaw-sim/content/registry_custom_materials.toml
```

## Declare the goods

Add item declarations and a recipe to a copy of
[`registry_v1.toml`](../../thaw-sim/content/registry_v1.toml):

```toml
[[items]]
id = "obsidian"
kind = "raw"
display_name = "Obsidian"

[[items]]
id = "ceramic"
kind = "processed"
display_name = "Ceramic"

[[recipes]]
id = "obsidian_to_ceramic"
input = "obsidian"
output = "ceramic"
yield_factor = 0.6
```

IDs start with a lowercase letter and contain lowercase letters, digits, or
underscores. A recipe must convert a registered raw item into a registered
processed item. Its yield is between zero and one. To place the raw item in an
episode, use its ID as `resource_type` in a `[[resources]]` entry. Pass the
registry with `--content-registry` when launching the simulator.

A Lua rule can instead add a registered raw item after a player uses an
episode control. The [scripted delivery example](../../episodes/lua_custom_material_delivery_dev.toml)
starts without Obsidian in its resource list; scanning the outpost berm
triggers its placement, then the team can make and deliver Ceramic. See the
[Lua deposit guide](lua_dynamic_deposits.md) and
[control authoring guide](authored_player_interactions_guide.md).

## Make a new resource and win a mission

`moon_ice` in the custom materials registry is an independent example of a
creator-named raw resource. Its `moon_ice_to_frostglass` recipe makes
Frostglass, and the mission asks the team to deliver Frostglass. Run it from
the repository root:

```sh
cargo run --bin thaw-sim -- \
    --config episodes/custom_raw_delivery_dev.toml \
    --content-registry thaw-sim/content/registry_custom_materials.toml
```

The episode puts Blue Moon Ice beside the outpost and gives the team a short
deadline. Use the offered Gather action, choose the offered Frostglass recipe
for the carried raw slot, then use the offered Deposit action. A live simulator
test performs this sequence from the unchanged episode file and checks that
the delivery wins. The same live test also wins the processed Ceramic example
and checks the Lua-added Obsidian route in its unchanged episode. See the
[custom mission win checks](../../tools/test_custom_material_missions.py).
The custom ID is the stable value used in TOML and actions;
the display name appears in recipe choices. No Rust item variant or dedicated
Gather/Process handler is needed.

## Unlock a custom recipe with research

A research node can unlock a registry recipe by its `recipe_id`. In the
[research mission](../../episodes/custom_material_research_dev.toml), the team
gathers Obsidian and makes Ceramic. Delivering Ceramic commits the research
choice, which unlocks the Silica-to-Glass recipe. The team then makes and
delivers Glass to win. The live [mission win check](../../tools/test_custom_material_missions.py)
starts from the original episode, confirms that research hides and then
reveals the Glass recipe, and completes both deliveries. Run it with the same
registry:

```sh
cargo run --bin thaw-sim -- \
    --config episodes/custom_material_research_dev.toml \
    --content-registry thaw-sim/content/registry_custom_materials.toml
```

The legacy `geothermal_fuel_recipe` option remains off. It is still needed
when research unlocks an alternate recipe for a built-in raw good. A custom
processed good can also trigger a research choice when the same item appears
in a `deliver_item_quantity` goal. Its outpost handoff advances the delivery
goal and commits any matching research choice in the same deposit.

## Build with a custom good

An episode registry can choose the processed good consumed by a built-in
structure. This example makes Ceramic the construction material for a
CommRelay:

```toml
[[buildings]]
id = "comm_relay"
material_cost = 1
material_item = "ceramic"
```

The [relay mission](../../episodes/custom_material_relay_dev.toml) makes
Ceramic from Obsidian, carries it to the basin, and builds a relay there. The
live mission test wins from this episode's original setup using the offered
Gather, Process, Move, and Build actions.
`can_build` reports the required item ID and whether the scientist has enough.
Omit `material_item` to keep the usual BuildingMaterial cost. This setting
applies to the existing FieldStation and CommRelay; it does not add a new
structure type.

## Repair with a custom good

A building can use a different processed good for repairs. Set
`repair_material_item` to a registered processed item on the same `[[buildings]]`
entry. Repair still consumes one item and restores 25% of the building's
maximum health. If omitted, repairs keep using BuildingMaterial. The
`can_repair` offer appears only when the structure is damaged, nearby, and the
scientist carries the required item; the offer names that item in
`material_item`.
Observed structures identify a custom repair material in `repair_material_item`
before the scientist carries it, so the team can plan the supply run. This field
is omitted for the default BuildingMaterial requirement.

In the [repair mission](../../episodes/custom_material_repair_dev.toml), Ceramic
builds the CommRelay, a scheduled quake damages it, and Glass repairs it. Both
products come from creator-defined recipes in the custom materials registry.
The mission is winnable from its starting settings with Gather, Process, Move,
Build, and Repair actions. The live [mission win check](../../tools/test_custom_material_missions.py)
waits for the configured quake, verifies the relay fell below the required
condition, repairs it with the offered Glass cost, and wins at the deadline.
Run it with the registry:

```sh
cargo run --bin thaw-sim -- \
    --config episodes/custom_material_repair_dev.toml \
    --content-registry thaw-sim/content/registry_custom_materials.toml
```

Subsystem maintenance is separate and continues to use BuildingMaterial.

## Refill an outpost subsystem

A processed good can refill one outpost subsystem buffer. Add `outpost_buffer`
to its registry item declaration and set it to `thermal`, `power`, or
`biofilter`:

```toml
[[items]]
id = "ceramic"
kind = "processed"
display_name = "Ceramic"
outpost_buffer = "thermal"
outpost_buffer_amount = 10.0
```

Ceramic then appears in the regular `can_deposit` offer. The amount is buffer
points per unit of Ceramic, so ten Ceramic adds 100 thermal points, up to the
buffer's maximum. Any positive finite amount is allowed. Normal deposits stop at
the subsystem's maximum; spoiled deposits apply the spoil factor to the full
delivered amount and cannot reduce the buffer below zero. A good mapped to
power is offered for deposit only while the power subsystem has positive
health, just like a built-in FuelRod.
The [buffer example](../../episodes/custom_material_buffer_dev.toml) gathers
Obsidian, processes Ceramic, and refills the thermal buffer through offered
Gather, Process, and Deposit actions. Its registry gives each Ceramic unit ten
thermal points. This mechanic demo has no mission objective. Run it with the
custom materials registry:

```sh
cargo run --bin thaw-sim -- \
    --config episodes/custom_material_buffer_dev.toml \
    --content-registry thaw-sim/content/registry_custom_materials.toml
```

The mapping applies to one subsystem per processed item, and the amount is
required whenever `outpost_buffer` is set. Built-in HeatCells, FuelRods, and
FilterCompounds keep their existing thermal, power, and biofilter targets at
one buffer point per item. An item without `outpost_buffer` can still be
deposited when it is a mission delivery good, but that delivery does not change
a subsystem buffer.

Model observations include `custom_deposit_effects` for custom processed goods
the acting scientist carries. Each row identifies its inventory slot, buffer
and amount per unit; a null buffer and amount indicate no buffer refill. The
model is not given registry entries for goods it does not carry. Recipe choices
continue to come from the scientist's current processing offers.
The custom research mission checks the reported Ceramic and Glass effects
against the actual buffer changes in both controller setups, then replays the
terminal score and metrics.

## Current boundary

Custom raw goods can be listed in the episode or added later by a Lua rule,
then gathered, carried, and processed with declared recipes.
Their IDs survive observations and simulator snapshots, and a snapshot cannot
be restored under a different custom item or recipe registry. A custom
processed good can be a mission delivery item, pay for a research choice tied
to that delivery, or refill one configured outpost subsystem buffer. Custom
goods can pay the configured construction or repair cost of an existing
FieldStation or CommRelay. They are not inputs to built-in events. Subsystem
maintenance still uses BuildingMaterial.
