# Make exploration change the world

Episodes can now fire an event when a scientist reaches a chosen zone. This
lets a creator make travel part of a mission: reaching a ridge can reveal a
resource pocket, wake a local threat, or start another supported event. The
event fires once the first time any scientist is in the configured zone. It
uses the existing deterministic event schedule and snapshot state.

In [`exploration_reveals_crystal_dev.toml`](../../episodes/exploration_reveals_crystal_dev.toml),
the CryoCrystal site is already at Relay Ridge, but frozen ground blocks
access. Reaching the ridge triggers a thaw surge that warms the zone past the
resource's access threshold. The team then gathers the crystal, makes a
FuelRod at the outpost, and delivers it to win. The example is exercised from
its original starting state using offered movement, gathering, processing,
and delivery actions.

Add an event to an episode like this:

```toml
[[disasters]]
id = 1
[disasters.trigger]
type = "when_agent_in_zone"
zone_id = 1
[disasters.effect]
type = "thaw_surge"
zones = [1]
amount = 0.6
```

`zone_id` must name an existing zone. The trigger checks all scientists and
fires once when at least one is physically inside that zone. A scientist
traveling on a route is not in either endpoint zone until arrival. It can also
be used as a condition in `all_of`. `thaw_surge` raises the selected zones'
thaw levels by `amount`, up to 1.0. It updates the terrain during the event;
resource sites whose `requires_thaw_level` is now met become gatherable on the
next simulation tick. This change is permanent. It does not change the global
thaw rate or cool a zone later.

This adds a new event trigger and one bounded environment effect to the
built-in simulator. Episode data still cannot attach arbitrary code or define
a general event plug-in. See the [event guide](event_condition_composition.md)
for the other trigger and composition options.
