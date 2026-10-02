# Combine conditions for one-shot world events

An event can now wait for several parts of the world to line up before it
fires. This example opens the CryoCrystal crossing only after the team commits
thermal research, builds a CommRelay in the basin, and the basin reaches the
configured thaw level:

```toml
[[disasters]]
id = 0
[disasters.trigger]
type = "all_of"

[[disasters.trigger.conditions]]
type = "when_research_complete"
node_id = "thermal_focus"

[[disasters.trigger.conditions]]
type = "when_structure_built"
structure = "CommRelay"
zone_id = 3

[[disasters.trigger.conditions]]
type = "at_thaw_level"
zone = 3
level = 0.3

[disasters.effect]
type = "set_route_open"
route_id = 4
open = true
```

At the firing tick, all listed conditions must be true. The event then fires
once and uses the existing snapshot state and visibility-filtered route event.
A condition that becomes true after an `at_tick` condition has passed does not
make the event fire later.

The current composition supports tick, thaw level, base health, committed
research, completed structures, resource stock, scientist presence in a
zone, and a used player control. A used-control condition stays true after the
one-use control is activated, so it can be combined with conditions that
become true later. It accepts two to eight conditions. Random rolls,
throughput windows, chained events, and nested groups retain their existing
standalone behavior because they need different timing or state semantics. For
an exploration mission that uses the zone-presence trigger to reveal a
resource, see the [ridge discovery mission](exploration_triggered_events.md).

The [ice-gate mission](../../episodes/operate_ice_gate_dev.toml) shows the
single-condition form: using the control opens its route and immediately
starts a resource event at the newly accessible site. The event reuses the
existing `resource_boom` effect; episode data still cannot define new effect
code.

Try [`research_build_thaw_unlock_dev.toml`](../../episodes/research_build_thaw_unlock_dev.toml),
which adds the combined trigger to the research-driven route example:

```sh
cargo run --bin thaw-sim -- --config episodes/research_build_thaw_unlock_dev.toml
```

The simulator test starts from that unchanged episode, gathers and processes
the offered materials, commits thermal research, builds the relay, and waits
for the basin to thaw. It confirms the crossing opens only after the example
has reached all three conditions:

```sh
cargo test -p thaw-sim shipped_research_build_thaw_example_opens_its_route_from_the_start
```

This combines existing world conditions and effects. It does not add custom
effects or a general event scripting language.
