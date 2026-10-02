# Add a player-operated control

An episode can place a visible, one-use control in an existing zone. A
scientist can use it to release one route gate, add a small, bounded amount of
a resource to one existing node, or send a trigger to an authored Lua rule.
This gives a team a direct choice that can change how it reaches or supplies a
site, or how its scripted world responds.

Try the [ice-gate mission](../../episodes/operate_ice_gate_dev.toml). The
scientist sees two controls at the outpost. One opens the crossing and starts
an event that adds another CryoCrystal deposit. The other sends a Lua trigger
that warms the Cryo Shelf on the following tick. The team then makes a FuelRod
and delivers it.

## Configure a control

Add an interaction to the episode TOML:

```toml
[[interactions]]
id = 1
name = "Release the ice gate"
description = "Open the crossing to the northern shelf."
zone_id = 0
position = { x = 0.0, y = 0.0 }
interaction_range = 12.0

[interactions.effect]
type = "release_route_gate"
route_id = 7
```

The matching route must opt into the closed gate:

```toml
[[map.routes]]
route_id = 7
zone_a = 0
zone_b = 1
initial_traversable = true
interaction_gate = true
```

The other supported effect deposits a bounded quantity into an existing
resource node:

```toml
[interactions.effect]
type = "deposit_resource"
resource_type = "cryo_crystal"
amount = 2.0
```

The control's `zone_id` and resource type must identify exactly one node.
The amount must be greater than zero and at most five. If a processed cost
item is configured with `cost_item`, it is paid only when the effect can be
applied. A full node, missing item, stale request, or already used control
does not consume anything.

The [field-cache mission](../../episodes/resource_cache_interaction_dev.toml)
starts with an empty CryoCrystal site. The team travels there, uses the control,
then gathers the new deposit, makes a FuelRod, and delivers it. Its live
[mission win check](../../tools/test_custom_material_missions.py) confirms the
site cannot be gathered before the control is used and completes the route
from the original episode settings.

A control can be held back until the team commits one or more research nodes.
Every listed node is required. The control stays visible while locked, with the
missing research named in its offer. The simulator checks the requirement again
when the scientist tries to use it, before charging a cost or applying the
effect:

```toml
required_research = ["thermal_focus"]
```

Each ID must name a node in the episode's tech tree. This can make research
open an authored intervention such as a route gate, field cache, or Lua-driven
world response.

A control can instead notify a Lua rule without changing a built-in game
object:

```toml
[interactions.effect]
type = "lua_trigger"
```

Episodes that use `lua_trigger` must be started with `--lua-mod`. The sorted
IDs of used controls are passed to Lua as its seventh `tick` argument on the
next tick. The script should store handled IDs in its continuation so the
effect happens once. This lets a control drive any consequence already
available through the bounded Lua effects without requiring an unrelated gate
or resource change.

## Use offers in a client

Observations list visible controls under `available_actions.can_interact`.
Each offer includes its numeric ID, name, description, location, range, cost,
and whether it is currently usable. Submit only an offered ID:

```json
{"Interact":{"interaction_id":1}}
```

Controls outside the scientist's view are omitted. Visible controls can be
unavailable because they are out of range, already used, unaffordable, or
their target is full. The simulator checks the conditions again when it
applies the action.

Every scientist registering for an episode with controls must advertise the
`interact` action:

```json
{"type":"register","agent_id":0,"supported_actions":["move","gather","process","deposit","interact"]}
```

Older clients may continue to omit `supported_actions` for episodes without
interactions. An interaction episode rejects unsupported clients before play.

Each control can be used once. Gate release does not override a flood or script
that closes the route. Resource deposits do not create a new node. `lua_trigger`
only notifies the selected Lua module; controls cannot contain scripts or
arbitrary expressions. A control can also start a scheduled world event. Use
`when_interaction_used` with the control's configured ID to reuse an existing
event effect, such as revealing a resource deposit. The event starts on the
same tick as the successful interaction and can be combined with other
conditions in an `all_of` trigger.
