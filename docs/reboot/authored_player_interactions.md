# Episode-authored player interactions

Status: the first playable action slice is implemented. See the
[authoring guide](authored_player_interactions_guide.md) and the
[ice-gate example](../../episodes/operate_ice_gate_dev.toml). It is not
admitted as a benchmark condition.

## What creators can add

An episode author can place named controls in a world and let players use a
new `Interact` action to change that world. For example, a team can reach a
gate control, activate it, and open a crossing to a resource site. The change
depends on a player's choice, rather than only on a timer, research completion,
or scripted rule. This adds a new kind of game loop to Thaw episodes.

All controls use one compiled action, `Interact { interaction_id: u32 }`.
Episode config gives each control a unique ID in that range, a player-facing
name, and one validated effect. A control can be used once per episode.
Episode data selects from a small typed effect list; it cannot run code.
Numeric IDs fit the existing action summaries used by rewards, replays, and
spectator records.

## First-slice definition

An interaction defines:

- A unique numeric ID from zero through `u32::MAX`, a short name, and a
  sentence that describes its effect.
- A zone and a position in that zone. A scientist can use the control only
  while in the same zone, on the ground rather than on a route, and within its
  configured interaction range.
- An optional cost in one processed item, paid from the acting scientist's
  inventory.
- One effect: release an authored gate on an existing route, or add a bounded
  amount to one existing resource node.
- A one-use limit. Repeating controls and charges are later work.

Illustrative config:

```toml
[[interactions]]
id = 1
name = "Release the ice gate"
description = "Open the crossing to the northern crystal shelf."
zone_id = 0
position = { x = 0.0, y = 0.0 }
interaction_range = 12.0

[interactions.effect]
type = "release_route_gate"
route_id = 7
```

The route opts into a separate closed interaction gate:

```toml
[[map.routes]]
route_id = 7
initial_traversable = true
interaction_gate = true
```

This is the current config shape. Validation rejects duplicate IDs,
unknown zones, routes, resources or cost items, raw-item costs, invalid
positions or ranges, zero or excessive deposit amounts, and unsupported
effects. A route effect must target an existing route with
`interaction_gate = true`, and only one control may release a given route.
A resource effect names a resource type and zone that identify exactly one
configured node; missing or ambiguous matches are
invalid. The amount must be positive and at or below a fixed cap of five
resource units per use. The offer is unavailable unless
`current_quantity + amount <= quantity_max`, so a failed or partial deposit
never consumes a cost item. The simulator rechecks this condition when it
applies the action in case the stock changed after the offer was made.

Route release is a separate gate state layered under ordinary route traversal.
`interaction_gate = true` marks a route as starting behind a closed gate. The
effective route is open only when the gate has been released and ordinary route
traversal is open. Releasing the gate does not change ordinary route state. A
flood, a `set_route_open(false)` event, or other world closure still makes the
route impassable. An ordinary `set_route_open(true)` cannot release a closed
interaction gate. When an ordinary closure clears, the released gate stays
open. This avoids letting an interaction undo a hazard or scheduled closure.

## Action, seat view, and clients

Add a typed `Interact` action and a `can_interact` list of visible controls.
Each entry includes its numeric ID, name, description, location, cost,
`available` and, when unavailable, a short reason such as out of range, already
used, missing cost or full target. List a control only while the scientist can
see its location. Omit `can_interact` when the list is empty so episodes
without controls retain their current observation shape. A scientist may see a
control before it is in interaction range; only entries with
`available: true` are legal actions. The control's effect and used state must
not leak through another scientist's filtered view.

The simulator rechecks visibility, range, use limit, cost and target when it
applies an action. Applying a valid action is atomic: the item and effect are
both committed, or neither is. When two scientists use a one-use control on
the same tick, requests are ordered by ascending scientist ID, independent of
message arrival order; the losing request pays nothing. A stale, invalid or
unaffordable request does not consume a charge or item. Interaction uses the
acting scientist's normal action for that tick.

The human seat shows a contextual button with the name, cost and short effect,
and explains why a visible control is unavailable. Agent prompts and MCP tools
must expose the offer and accept its ID. Python bindings, action catalogs,
Gymnasium and PettingZoo adapters, action masks, macros, replay records and
spectator events need an explicit mapping. The agent and human views use the
same seat-filtered offers; spectator truth may show all controls. Before
registration, `info` reports `required_actions`, including the lowercase ID
`interact` for episodes that contain controls. Each scientist's registration
request includes an optional `supported_actions` list. An interaction episode
rejects a scientist that does not list `interact`, before the episode starts.
Every maintained adapter maps the action; an external adapter without support
must fail at reset after checking `required_actions`, not silently run an
episode its action space cannot complete.

The wire change must be additive for episodes without interactions: their
serialized observations retain the existing shape. Older clients omit
`supported_actions` and remain compatible with ordinary episodes. Registration
is per scientist, so every seat must advertise `interact` for an interaction
episode. An older client that omits it is rejected before any scientist acts.

## Snapshot and determinism

The only new runtime state is whether each one-use control has fired and which
authored route gates have been released. Snapshots include both. Restoring
before use leaves the control available; restoring after use keeps it
unavailable. Resource changes continue through their existing snapshotted
state. Replaying the same actions after a restore must reproduce the same
costs, effects, offers and seat observations.

The mechanic declaration names the action, interaction state, route or
resource state written, observations affected, snapshot version and
certification hook, as required by the
[mechanic authoring template](../../templates/mechanic/README.md). The action
draws no randomness. Every committed determinism reference must continue to
pass. This playable slice does not by itself certify a benchmark mechanic.

## Runnable mission and legal-action proof

Add `episodes/operate_ice_gate_dev.toml`. Its small two-zone map has a control
in the base zone, a closed route, and a CryoCrystal site beyond that route. The
mission asks the team to make and deliver one FuelRod before a short deadline.
The intended win path is to use the control, move across the newly released
gate, gather CryoCrystal from a `can_gather` offer, return, process it using a
`can_process` offer, and deliver the FuelRod using a `can_deposit` offer.

Add a deterministic live witness from the unchanged starting config. At each
step it reads the current observation and submits only offered actions. It
checks initial offer visibility and range, the `Interact` action summary, the
released route in the seat's view, the newly reachable resource offer, and the
final delivery. It also checks that the unreleased gate blocks the mission's
resource path and that an out-of-range or stale action costs nothing. The
resource-deposit effect gets a live test that checks the exact stock increase
and item cost, plus focused tests for a full node, an ambiguous target, zero
amount, and an amount above the cap. When two scientists use a
one-use control on the same tick, reversing message arrival order must produce
the same winner, cost and effect. A focused save/restore test forks immediately
before and after use and compares the continued world and seat observations.

## Acceptance checks

- Config tests accept the route-opening example and reject duplicate IDs,
  missing targets, invalid costs, out-of-range values, and deposits above the
  cap.
- Offers respect range and seat visibility. The human seat, agent observation,
  Python binding, action mask and MCP path all describe and submit the same
  offered interaction. Clients advertise supported actions; old clients are
  refused before play only on interaction episodes.
- `info.required_actions` names `interact` before registration, and an old
  client that omits the capability is refused before the first action. A
  mixed team is rejected when even one scientist omits it; the sim never
  starts the episode.
- The interaction applies its effect once. Stale, hidden, unaffordable,
  repeated and simultaneous losing requests do not consume items or partly
  change the world.
- The runnable mission wins from its original config using only offered
  actions, and its closed-route negative behaves as expected.
- Releasing a route gate cannot bypass a flood or script closure; the released
  route opens again when that closure clears.
- Duplicate controls for the same route gate are rejected, and using a control
  for an already released gate is unavailable and costs nothing.
- A resource target resolves to exactly one node. Invalid, full, and ambiguous
  targets do not consume an item or partially change the node. The amount is
  accepted only when current stock plus the deposit stays at or below maximum.
- Simultaneous use resolves by scientist ID, independent of message arrival
  order; only the winner pays.
- Snapshots before and after use continue exactly. Existing episodes with no
  interactions preserve their wire shape and behavior.
- `Interact` round-trips through JSON and MessagePack, and empty
  `can_interact` remains absent from legacy observations.
- The README, episode index, rulebook, action/API guide and gameplay authoring
  skill explain what a creator can add and name the limits.

## Limits of this slice

This is not a general scripting API or a claim that creators can register new
Rust actions. It adds no arbitrary expressions, loops, delayed effects,
repeating controls, multi-step interactions, item creation, arbitrary map
objects beyond the controls themselves, zone or route creation, or direct
access to simulator state. Each control
performs one compiled effect against an existing route or zone. Benchmark use
still requires the mechanic card and its certification evidence.

## Roadmap fit

This is one concrete configurable command for the action hierarchy in the
[platform roadmap](platform_roadmap.md#world-interface-and-coordination-systems).
It also exercises the declared action, state, snapshot and observation
surfaces in the mechanic contract. It does not complete the action hierarchy,
content registry, or deterministic mod sandbox.
