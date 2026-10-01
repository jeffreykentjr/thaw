# Change an existing route after research

An event can open or close an existing route when its trigger fires. For
example, this schedule opens route 4 after the team completes `thermal_focus`:

```toml
[[disasters]]
id = 0
[disasters.trigger]
type = "when_research_complete"
node_id = "thermal_focus"
[disasters.effect]
type = "set_route_open"
route_id = 4
open = true
```

Set `open = false` to close the route. `route_id` must name a route in the map;
the effect changes whether that crossing is traversable and does not create a
new route. The route state is included in snapshots, so continuing from a save
keeps the crossing open or closed.

Try [`research_route_unlock_dev.toml`](../../episodes/research_route_unlock_dev.toml).
It starts with the crossing between zones 3 and 4 closed. Completing thermal
research opens it to the CryoCrystal site in zone 4. From the repository root,
run:

```sh
cargo run --bin thaw-sim -- --config episodes/research_route_unlock_dev.toml
```

This is an experimental route effect on a fixed map. It supports existing
routes and the simulator's existing event triggers; it does not add route
creation or arbitrary event handlers.
