# Add a resource deposit with Lua

A local Lua rule can add a registered raw resource to an existing zone during
an episode. For example, run the built-in deposit rule from the repository
root:

```sh
cargo run --bin thaw-sim -- --config episodes/route_phased.toml \
  --lua-mod thaw-sim/content/lua_new_ore_deposit.lua
```

At tick 8, the rule adds 12 units of geothermal ore in zone 2. The deposit
uses that zone's position, has quality 0.7, and regrows by 0.25 units per
tick. The script saves a `deposit_added` flag in its continuation so the
example creates the deposit once. Lua continuations and created deposits are
included in snapshots.

The `add_resource_deposit` effect accepts an existing `zone_id`, any raw
resource registered for the episode, and finite quantity, quality, and
regrowth values. That includes creator-defined goods when the simulator is
started with their content registry. Quantity must be positive and is limited
to 100, quality to 0 through 1, and regrowth to 0 through 100. A world can
contain at most 256 nodes for this hook. The simulator assigns the new node a
deterministic ID from its saved entity-ID sequence. Deposits appear on the
next simulation tick after the Lua rule emits the effect.

The [Lua custom-resource mission](../../episodes/lua_custom_material_delivery_dev.toml)
starts without an Obsidian node. Use its one-time scan control to trigger the
Lua rule; on the following tick, the rule adds the registered raw good at the
outpost. The team can then gather it, process Ceramic, and deliver the result
to win. Run the episode with both the script and the registry that declares
Obsidian and its recipe:

```sh
cargo run --bin thaw-sim -- \
  --config episodes/lua_custom_material_delivery_dev.toml \
  --content-registry thaw-sim/content/registry_custom_materials.toml \
  --lua-mod thaw-sim/content/lua_custom_raw_deposit.lua
```

This combines player decisions with creator-defined materials and recipes,
without listing the deposit in the episode file. The hook still exposes only
the documented node and route effects. It does not provide arbitrary world
access. The [custom mission win check](../../tools/test_custom_material_missions.py)
plays the scan, gathers the new deposit, crafts Ceramic, and wins from this
episode's original setup.
