# Make exploration change the world

Episodes can now fire an event when a scientist reaches a chosen zone. This
lets a creator make travel part of a mission: reaching a ridge can reveal a
resource pocket, wake a local threat, or start another supported event. The
event fires once the first time any scientist is in the configured zone. It
uses the existing deterministic event schedule and snapshot state.

In [`exploration_reveals_crystal_dev.toml`](../../episodes/exploration_reveals_crystal_dev.toml),
the team starts with no gatherable resources. Reaching Relay Ridge triggers an
event that reveals a CryoCrystal deposit there. The team must then gather the
crystal, make a FuelRod at the outpost, and deliver it to win. The example is
exercised from its original starting state using offered movement, gathering,
processing and delivery actions.

Add an event to an episode like this:

```toml
[[disasters]]
id = 1
[disasters.trigger]
type = "when_agent_in_zone"
zone_id = 1
[disasters.effect]
type = "resource_boom"
zones = [1]
resource_type = "cryo_crystal"
quantity = 20.0
quality = 1.0
```

`zone_id` must name an existing zone. The trigger checks all scientists and
fires once when at least one is physically inside that zone. A scientist
traveling on a route is not in either endpoint zone until arrival. It can also
be used as a condition in `all_of`. The effect can be any currently supported
event effect; `resource_boom` adds a visible deposit to the chosen zone. A one-way trigger
does not undo itself when the scientist leaves. Use a second scheduled event
when you want the world to change again later.

Changing a route's reported traversability does not currently block scientist
movement. Use route events to change the route display, not as a locked-door
mechanic.

This adds a new event trigger to the built-in simulator. It does not let an
episode invent new event effects, attach arbitrary code, or define a general
event plug-in. See the [event guide](event_condition_composition.md) for the
other trigger and composition options.
