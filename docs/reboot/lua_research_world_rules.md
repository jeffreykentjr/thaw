# Change the world after a research choice

Lua mechanic scripts can read the IDs of research nodes already committed in
an episode's tech tree. The list is sorted and passed as the fifth argument to
`tick`, after the existing route list:

```lua
function tick(tick, nodes, state, routes, researched)
    -- inspect researched node IDs and return bounded effects
end
```

Existing scripts can keep accepting three or four arguments. Lua ignores the
extra argument. Episodes without a research tree pass an empty list.

The [branching research example](../../thaw-sim/content/lua_research_world_rules.lua)
works with `episodes/tech_choice_dev.toml`. Depositing a HeatCell commits
`thermal_focus` and adds one geothermal ore deposit in existing zone 2.
Depositing a FuelRod commits `power_focus` and adds one CryoCrystal deposit in
zone 2. With no committed choice, it adds nothing. A saved continuation keeps
the one-time decision across restore.

Run the example from the repository root:

```sh
cargo run --bin thaw-sim -- --config episodes/tech_choice_dev.toml \
  --lua-mod thaw-sim/content/lua_research_world_rules.lua
```

This is a bounded way for a research choice to change an existing world. Lua
still has no general world-generation or arbitrary game-rule API: it can only
use the documented effects, resource limits, existing nodes, routes and zones.

The runnable behavior and snapshot restore are covered by
`thaw-sim/src/snapshot_tests/lua_research_aware_rules_tests.rs`.
