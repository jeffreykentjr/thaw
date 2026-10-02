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

The same episode also supports
[`lua_research_thaw.lua`](../../thaw-sim/content/lua_research_thaw.lua).
After `thermal_focus` is committed, that script raises thaw in zone 5 until its
Xenoflora and CryoCrystal sites reach their configured access level. The
`power_focus` branch instead thaws zone 6 and reveals geothermal ore. The script
reads each zone's current `thaw_level`, changes at most one quarter per zone per
tick, and clamps the world between fully frozen and fully thawed. It can also
use a negative change to cool a zone. This example has no mission objective;
its simulator test checks the branch choice, resource access, and snapshot
continuation.

Run the example from the repository root:

```sh
cargo run --bin thaw-sim -- --config episodes/tech_choice_dev.toml \
  --lua-mod thaw-sim/content/lua_research_world_rules.lua
```

This is a bounded way for a research choice to change an existing world. Lua
still has no general world-generation or arbitrary game-rule API: it can only
use the documented effects, resource limits, existing nodes, routes and zones.
To try the research-driven thaw rule instead, run:

```sh
cargo run --bin thaw-sim -- --config episodes/tech_choice_dev.toml \
  --lua-mod thaw-sim/content/lua_research_thaw.lua
```

The runnable behavior and snapshot restore are covered by
`thaw-sim/src/snapshot_tests/lua_research_aware_rules_tests.rs`.
The zone-thaw behavior and snapshot restore are covered by
`thaw-sim/src/snapshot_tests/lua_research_thaw_tests.rs`.
