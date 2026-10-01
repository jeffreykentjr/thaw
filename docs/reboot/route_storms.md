# Scheduled route storms

An episode can temporarily slow travel on selected routes with a compact
route-only schedule under `[map]`. For weather schedules that combine route
effects with local recovery changes, see the
[scheduled weather guide](scheduled_weather_effects.md).

Add one or more schedules under `[map]`:

```toml
[[map.route_storms]]
route_ids = [0, 3]
start_tick = 100
end_tick = 500
slowdown_multiplier = 2.0
```

The start tick is included and the end tick is excluded. A multiplier of `2.0`
halves movement speed while a scientist is crossing a selected route. Movement
uses the active value every tick, so a storm that starts or ends during a
crossing changes that crossing at the same tick. Energy cost still follows the
distance traveled; the storm does not add a separate energy penalty.

Each schedule needs at least one existing route, a positive start tick, a later
end tick, and a multiplier greater than `1.0` and at most `4.0`. Schedules on
the same route cannot overlap. With no schedules, routes behave as before.

The acting scientist's `visible_routes` reports an active storm with
`movement_speed_multiplier` and `slowdown_ends_at_tick`. For example, a value of
`0.5` means the route currently allows half normal movement speed; the end tick
is exclusive. Both fields are absent when the route has no active slowdown.
These fields are included only for routes visible to that scientist. Published
shared-route notes retain the values seen when the route was published.

Try the small playable example from the repository root:

```sh
cargo run --bin thaw-sim -- --config episodes/route_storm_dev.toml
```

The example slows the route from the outpost to the north-west resource zone
between ticks 25 and 800. Snapshot restore uses the saved simulation tick and
the same episode configuration to continue the schedule.
