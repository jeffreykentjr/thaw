# Deterministic WASM mod: outpost buffer tick hook

This development-only slice runs one local WASM module after the outpost's
ordinary drain and before episode outcome checks. It uses Wasmi's interpreter
with fuel metering, no host imports, no start function, integer-only guest
operations, and a fresh instance each tick. The sample at
`thaw-sim/content/biofilter_pulse.wat` removes one unit of biofilter buffer per
tick. It is opt-in:

```
thaw-sim --config episodes/route_phased.toml \
  --wasm-mod thaw-sim/content/biofilter_pulse.wat
```

The module must export `tick(i64 tick, i32 buffer_milli, i32 continuation) ->
i64`. The result's upper 32 bits are the next continuation value. Its lower
32 bits are a signed change to the selected buffer in thousandths, limited to
plus or minus one buffer unit each tick and clamped to the outpost maximum.
The guest receives no ECS world, map, other subsystem, socket, clock source,
or random stream. It has no host imports. Its linear memory and globals, if
present, are reset every tick; only the returned continuation persists. The
module is limited to 64 KiB of source, 64 KiB of linear memory, and 10,000
units of interpreter fuel per call. Invalid imports, wrong signatures, traps,
fuel exhaustion, and out-of-range changes fail the episode with a diagnostic.

The saved continuation and module identity are in opt-in world snapshots.
Restoring a modded snapshot under a different module or without a mod fails
before changing the world. Ordinary episodes have no new snapshot field. The
`wasm_outpost_buffer_tick` mechanic declaration names the ECS access of
the host hook; the guest ABI further limits its write to the buffer field.

The Rust tests run the sample through the real tick schedule, compare it with
an unmodded episode, and compare exact world and observation continuations
after a snapshot restore. They also reject a different module and a module
without the required capability, and exercise forbidden imports and fuel
exhaustion. This is one mod capability, not a general ECS plugin API or a
certified benchmark variant. The local switch blocks the simulator's built-in
recording outputs. A caller who records the socket session externally must
retain the module with the trace.

## Selected outpost-buffer capability

An external module can now target one of the three outpost buffers with
`--wasm-mod-lane thermal|power|biofilter`. The default remains biofilter, so
the original command and guest bytes keep their behavior. For example:

```
thaw-sim --config episodes/route_phased.toml \
  --wasm-mod thaw-sim/content/thermal_pulse.wat --wasm-mod-lane thermal
```

The guest still receives only the selected buffer value, tick and saved
continuation, and can change that buffer by at most one unit per tick. It
cannot inspect or mutate the other lanes through this interface. The host
hook declares the union of the three possible Bevy component writes; the
selected lane narrows which one it actually changes. The thermal sample adds
one unit per tick. A live schedule test finds the thermal buffer higher than
an unmodded twin after two ticks while power and biofilter remain equal. It
then restores a snapshot and compares exact subsequent world and observation
traces. Restoring that snapshot with the same guest bound to power fails
before changing the world. Invalid lane names and a lane flag without a
module fail at command-line parsing.

This remains one local, development-only module at a time. The interface does
not grant general ECS access, install third-party mechanics into the built-in
declaration list, or certify a benchmark scenario. Ordinary episodes and the
existing biofilter command are unchanged.

## Lua resource-regrowth rule

The simulator also accepts a local Lua script for a narrowly defined world
rule. Try the checked-in xenoflora example from the repository root:

```sh
cargo run --bin thaw-sim -- --config episodes/route_phased.toml \
  --lua-mod thaw-sim/content/lua_xenoflora_regrowth.lua
```

The script defines `tick(tick, nodes, state)` and returns a list of typed
effects plus its next state. Each node view includes its resource, zone,
quantity, regrowth rate, and accessibility. The Lua hook can change the
regrowth rate of an existing node with `set_node_regen_rate`, or set its current
quantity with `set_node_quantity`. Quantity must be finite and between zero and
that node's maximum. The depletion example shows a rule that lowers one
xenoflora node over time:

```sh
cargo run --bin thaw-sim -- --config episodes/route_phased.toml \
  --lua-mod thaw-sim/content/lua_xenoflora_depletion.lua
```

Both effects operate on existing resource nodes. The script cannot create
nodes or change their maximum quantity.

The sandbox limits script size, memory, work per tick, node count, effect count,
and saved state. Lua has no filesystem, network, wall clock, or random-number
access. The continuation is part of snapshots, and restoring a modded snapshot
requires the same script. Metrics and live spectator output remain available.
The public Python API test checks the rate in the seat's observed resources,
and a snapshot test checks exact continuation.

## Lua route gates

Lua scripts also receive a read-only list of the episode's routes by ID and
can temporarily open or close an existing route with `set_route_open`. The
script can close an ordinary route and later reopen it, but it cannot override
a route closed by flooding or another world rule. Movement, route publication,
live views, and replay observations all use the combined route state. Existing
scripts with three `tick` arguments continue to work; the route list is an
optional fourth argument. A fifth optional argument supplies the sorted IDs of
committed research nodes; a sixth supplies the existing zones and their
pollution levels when extraction pollution is enabled; a seventh supplies
sorted IDs for one-use controls that players have activated. See the
[research-driven deposit example](lua_research_world_rules.md).

Try the causeway example. It closes the direct route between zones 0 and 1
for three ticks in each four-tick cycle, so scientists take the open detour
through zone 2:

```sh
cargo run --bin thaw-sim -- --config episodes/route_phased.toml \
  --lua-mod thaw-sim/content/lua_route_gate.lua
```

The route is still reported through the existing `traversable` observation
field. A focused simulation test checks detouring, that a script cannot
reopen a world-closed route, and exact continuation after snapshot restore.

### React to a player-used control

The `used_controls` argument is cumulative. Store handled IDs in the script's
`state` continuation so an effect does not repeat on every later tick. The
continuation is included in snapshots.

Try the ice-gate episode with the shelf-thaw rule:

```sh
cargo run --bin thaw-sim -- --config episodes/operate_ice_gate_dev.toml \
  --lua-mod thaw-sim/content/lua_control_thaw.lua
```

The episode has two controls. The gate control releases the route and starts
the configured world event. The second is a `lua_trigger` control: it has no
built-in effect, and the episode requires `--lua-mod`. On the following tick,
the Lua rule sees that control's ID, adds one bounded thaw pulse to the Cryo
Shelf, and remembers that it has done so. The existing zone and thaw limits
still apply. Older scripts can keep their earlier function signatures because
Lua ignores additional arguments.

This connects player actions to the current set of bounded Lua effects. It
does not add new actions or give scripts unrestricted access to simulator
state.

### Adjust pollution in existing zones

When an episode enables `extraction_pollution_per_gather`, the sixth Lua
argument lists each existing zone and its current pollution level. A script
can return one `adjust_zone_pollution` effect for a zone per tick, with a
`pollution_delta` from `-0.25` through `0.25` (but not zero). Positive values
add pollution; negative values clean it. The change is clamped to the existing
pollution range of zero to one. The pollution state is already part of episode
snapshots, so restoring with the same script continues the same cleanup or
buildup.

Gather geothermal ore to raise pollution. The checked-in cleanup rule then
lowers each dirty zone by up to 0.25 per tick, letting xenoflora recover
faster as its local pollution falls:

```sh
cargo run --bin thaw-sim -- --config episodes/ecology_research_regrowth_dev.toml \
  --lua-mod thaw-sim/content/lua_pollution_cleanup.lua
```

Radio range also recovers when the episode enables `pollution_signal_loss`.
Pollution effects require extraction pollution; they do not create pollution
state in episodes where that option is absent. A live-schedule test checks the
bounded cleanup, increased xenoflora recovery, and exact snapshot continuation.

Lua can also set the quality of an existing resource node with a bounded
`set_node_quality` effect. Quality must stay between 0 and 1. The
`lua_high_grade_cryo.lua` example improves all cryo crystal nodes; the
simulator then carries that grade through gathering and processing.
In its small example episode, the higher-grade crystal produces three FuelRods
instead of one. This hook is experimental and changes existing nodes only.

## Lua local-thaw rules

Lua scripts receive each existing zone's `thaw_level` in the zone list. They
can return one `adjust_zone_thaw` effect per zone per tick, with a nonzero
`thaw_delta` from `-0.25` through `0.25`. The simulator clamps thaw to 0 through
1, updates terrain and biosphere through the normal thaw system, and reevaluates
thaw-gated resource access. A negative delta can cool a zone again. This changes
selected zones, not the episode's global thaw rate or thaw centers.

[`lua_research_thaw.lua`](../../thaw-sim/content/lua_research_thaw.lua) works
with `episodes/tech_choice_dev.toml`: committing `thermal_focus` gradually
opens the two resource sites in zone 5, while `power_focus` opens geothermal ore
in zone 6. Run it from the repository root:

```sh
cargo run --bin thaw-sim -- --config episodes/tech_choice_dev.toml \
  --lua-mod thaw-sim/content/lua_research_thaw.lua
```

This lets an authored script make a research choice change local climate and
resource access. It still uses existing zones, terrain categories, and resource
nodes; it does not add a new climate model or arbitrary simulation system. The
focused simulator test checks both branches and snapshot restore.

## Composing route gates and recovery: race the thaw

[`episodes/race_the_thaw_dev.toml`](../../episodes/race_the_thaw_dev.toml) and
[`lua_race_the_thaw.lua`](../../thaw-sim/content/lua_race_the_thaw.lua) show a
small composition of the existing route and resource effects. Its extraction
task is to bring one FuelRod to the depot by tick 80. CryoCrystal is available
only on the outer ridge, so players must follow the newly opened route, gather
and process it, then return to the outpost. As the thaw front reaches each
zone, xenoflora recovery there rises from 0.1 to 0.5 units per tick. Route and
resource changes are visible through the existing observations.

Try it from the repository root:

```sh
cargo run --bin thaw-sim -- --config episodes/race_the_thaw_dev.toml \
  --lua-mod thaw-sim/content/lua_race_the_thaw.lua
```

This is an experimental demonstration on a three-zone episode, not a general
climate system. The supported Lua effects can change existing nodes, gate
existing routes, and add deposits of any registered raw resource to existing
zones. They can also adjust pollution in existing zones when extraction
pollution is enabled. See
the [deposit guide](lua_dynamic_deposits.md) and the
[research-driven example](lua_research_world_rules.md). Lua still cannot add
zones, routes, resource types, actions, event callbacks, custom observations,
or arbitrary simulation systems. This is a deliberately short, hand-authored
task, not a certified scenario or a general game-definition format.

This is an experimental first step toward creator-authored mechanics. It does
not yet support new actions, event callbacks, custom observations, new
resource types, or arbitrary ECS changes. The separate WASM hook above changes
an outpost buffer through a different, similarly narrow interface. Neither is
a general game-mod API or a certified benchmark mechanic.
