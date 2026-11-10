# Thaw ZMQ API reference

This is the interface between the sim (`thaw-sim`) and the programs that play it
or watch it. The types are defined in the `thaw-protocol` crate (version 0.13.0 in
this tree): `types.rs` for actions and messages, `wire.rs` for the control
socket, observations and global state, `spectator.rs` for the spectator stream.
Rust clients can depend on the crate; the release process is in `CONTRIBUTING.md`. The
game rules the observations describe are in `docs/rulebook.md`.

## Running the sim for a client

```
cargo build --release
target/release/thaw-sim --config episodes/latstress_1x.toml --json-mode --manual-step
```

Flags (`thaw-sim --help`):

| flag | effect |
|---|---|
| `-c, --config <path>` | episode config TOML (default `episodes/route_phased.toml`) |
| `--realtime` | run at the config's `tick_rate` in wall time |
| `--manual-step` | advance only when a client sends `advance_ticks` |
| (none of `--tcp`, `--ipc`) | bind every socket on a loopback TCP port the OS assigns and announce the endpoints (see Sockets) |
| `--tcp` | bind the fixed loopback TCP endpoints |
| `--ipc` | bind the fixed IPC endpoints (the default before endpoints were assigned per process) |
| `--endpoints-file <path>` | also write the bound endpoints as JSON to this file once every socket is bound |
| `--json-mode` | JSON on every socket instead of MessagePack |
| `--metrics-path <path>` | binary per-tick metrics log; none is written without it |
| `--zmq-obs`, `--zmq-act`, `--zmq-state`, `--zmq-ctrl <endpoint>` | override one socket's endpoint |
| `--zmq-spectate <endpoint>` | publish the spectator stream on this PUB endpoint (off when omitted); `auto` or a `*` port binds a port the OS assigns |
| `--spectate-every <n>` | one spectator frame every n ticks (default 1) |
| `--spectate-name <name>` | episode name in the spectator header (default: the config file stem) |
| `--protocol-version <ver>` | exit with status 2 unless the sim was built with this thaw-protocol version |
| `--handshake-timeout <sec>` | exit if every agent has not registered and sent ready in time (default 120) |
| `--print-corruption-schedule [--seed <n>]` | print the realized corruption schedule (`{"seed", "dry_run", "onsets": [{"agent", "tick"}]}`) and exit |
| `--corruption-log <path>` | one JSON line per corruption schedule, onset, stage change, mimic Noop, spoiled deposit, quarantine and refusal; none is written without it |

Without `--realtime` or `--manual-step` the sim runs as fast as it can once every
agent is ready, and an episode finishes in well under a second, so a client
that decides at human or model speed needs one of the two. The prose of the
sim's `rules` answer is compiled in from `thaw-rules.json`, so that answer does
not depend on the directory the sim was started from.

The Python harness in `openreward/sim_manager.py` starts the sim this way for
every runner in `tools/`: `--json-mode --endpoints-file PATH`, reading the
OS-assigned loopback ports back from PATH, `--manual-step` for synchronous
runs, and a generated copy of the config with the requested tick rate and
seed. A sim binary too old for `--endpoints-file` gets `--tcp` and free ports
picked by the harness instead.

## Sockets

The sim binds every socket; clients connect.

| socket | ZMQ type | `--ipc` endpoint | `--tcp` endpoint | direction |
|---|---|---|---|---|
| obs | PUB | `ipc:///tmp/thaw-obs` | `tcp://127.0.0.1:9100` | sim to agent |
| act | PULL | `ipc:///tmp/thaw-act` | `tcp://127.0.0.1:9101` | agent to sim |
| state | PUB | `ipc:///tmp/thaw-state` | `tcp://127.0.0.1:9102` | sim to observers |
| ctrl | REP | `ipc:///tmp/thaw-ctrl` | `tcp://127.0.0.1:9103` | request and reply |
| spectate | PUB | none | none | sim to viewers, only with `--zmq-spectate` |

Without `--ipc` or `--tcp`, every socket binds loopback TCP on a port the OS
assigns (`tcp://127.0.0.1:*`), so any number of sims run on one machine
without choosing ports. Once every socket is bound the sim prints one line on
stdout,

```
THAW_ENDPOINTS {"obs":"tcp://127.0.0.1:53412","act":"tcp://127.0.0.1:53413","state":"tcp://127.0.0.1:53414","ctrl":"tcp://127.0.0.1:53415","spectate":null,"pid":4242}
```

and with `--endpoints-file PATH` writes the same JSON to PATH, renaming a
complete temporary file into place so a file that exists is complete.
`spectate` is the bound `--zmq-spectate` endpoint, or null. A `--zmq-*`
endpoint overrides its socket in every mode. `--ipc` and `--tcp` bind fixed
endpoints, so two sims with the same one collide.

The TCP endpoints bind loopback only: the control socket accepts `restore`,
which replaces the whole world, so it is not exposed to the network unless an
explicit endpoint asks for that (for example `--zmq-ctrl tcp://0.0.0.0:9103`
inside a container).

## Encoding

Every payload is MessagePack by default and JSON with `--json-mode`. The same
setting applies to every socket.

- **JSON** gives objects with the field names shown in this document.
- **MessagePack** normally uses `rmp_serde::to_vec`, which encodes a struct as
  an array of its fields in declaration order. Starting with protocol 0.10.0,
  on a scheduled-corruption, raw-cache, or maintenance-enabled episode,
  observations instead use a named MessagePack map so optional fields decode
  in the right positions. Decode both with the `thaw-protocol` types, or use `--json-mode`
  for named fields throughout; the Python harness uses JSON. A client that
  decodes raw MessagePack must accept either an array or a map for an
  observation. The sim accepts requests and actions encoded either way.
- **Spectator messages** are the exception: they are MessagePack with named
  fields (or JSON with `--json-mode`), so they decode to maps.

Enums are externally tagged: a unit variant is its name as a string (`"Noop"`,
`"Broadcast"`), and any other variant is a one-key object (`{"Gather": {...}}`).

## Framing

| socket | frame |
|---|---|
| obs | `[agent_id: u32 LE][tick: u64 LE][payload]` |
| act | `[agent_id: u32 LE][payload]` |
| state | `[tick: u64 LE][payload]` |
| ctrl | `payload` (a bare request, a bare reply) |
| spectate | `payload` (no prefix; subscribe with an empty filter) |

Subscribe to one agent's observations with the 4-byte little-endian agent id as
the SUB filter.

## Handshake

1. Connect a REQ socket to ctrl.
2. Send `register` for each agent id you control (0 to `agent_count - 1`). The
   reply carries the episode description.
3. Connect a SUB socket to obs with each agent's id as a filter, and a PUSH socket
   to act.
4. Send `ready` for each agent.
5. The episode starts once every agent in the config is registered and ready.
   One client may register all of them; the runners in `tools/` do.

Observations are published every tick for every registered agent, unless an
`advance_ticks` request asks for fewer (see below). In `--manual-step` mode a
tick runs only after an `advance_ticks` request, and the sim runs the
requested ticks back to back as soon as the request arrives, with no pacing
between them.

## Control requests

Each request is an object with a `type` field. Errors come back as
`{"status": "error", "error": "..."}`.

| request | reply |
|---|---|
| `{"type": "register", "agent_id": 0, "supported_actions": ["move", "interact"]}` | `{"status": "ok", "episode": EpisodeInfo}`; an error for an id out of range or already registered. Episodes with authored controls require each scientist to advertise `interact`; the field stays optional for older clients on other episodes. |
| `{"type": "ready", "agent_id": 0}` | `{"status": "ok"}`; an error if the agent is not registered |
| `{"type": "info"}` | the same reply as `register`, without registering |
| `{"type": "rules"}` | the running episode's rules: `{"status": "ok", "version": 2, "game_mode", "actions", "mechanics", "subsystems"}`. `actions` lists only the actions this episode accepts and `mechanics` only the mechanics it switches on; each entry carries the prose from `thaw-rules.json` and a `parameters` object with this episode's values. Schedules, seeds and other hidden state are never included. A fauna entry describes only the kinds the episode can produce, and its `leviathan_departure_ticks` lists each stay a leviathan of this episode can have (a schedule entry's own `departure_ticks` where set). `{"status": "error", "error": "..."}` when the rules cannot be produced, for example when the prose has no entry for an action or mechanic the episode uses |
| `{"type": "spectate"}` | `{"obs_endpoint": "...", "state_endpoint": "..."}` (the spectate socket is not listed) |
| `{"type": "advance_ticks", "count": n, "actions_sent": k, "observe": "every"}` | `{"status": "ok"}` (with `actions_received` when `actions_sent` is given), and n more ticks run; an error unless the sim runs with `--manual-step` (see below) |
| `{"type": "final_score"}` | the final `EpisodeScore` once the episode has ended, `{"status": "pending"}` before |
| `{"type": "snapshot"}` | `{"status": "ok", "tick": t, "format_version": v, "snapshot": bytes}` |
| `{"type": "restore", "snapshot": bytes}` | `{"status": "ok", "tick": t}` |

`final_score` exists because the state socket is lossy: a client that misses the
terminal message on it can still fetch the score reliably.

### Snapshot and restore

- Both need `--manual-step`, and a snapshot is refused while a requested tick is
  still pending. Before the episode starts both return an error.
- `tick` in a snapshot reply is the last completed tick; the snapshot holds the
  world after it, random streams included.
- The snapshot is opaque. Only a sim built from the same source reads it, and a
  sim refuses other `format_version` values. Restore into a sim running the same
  episode config.
- In MessagePack the bytes are a bin value. In JSON they are a standard base64
  string with padding, and restore also accepts an array of integers.
- After a restore the next tick the sim runs is `tick + 1`. The spectator stream
  republishes its header, and its next frame has the restored tick.

`tools/engine/snapshot.py` is a Python client for both requests.

### advance_ticks and the action socket

Actions travel on the action socket and `advance_ticks` on the control socket,
so an action sent just before the request can still be in flight when the
first requested tick reads the action socket, and it then lands a tick late
(issue #292). `actions_sent` (optional) is the number of action messages the
client has sent on its action socket since it connected. With it, the sim
reads the action socket until it has received at least that many action
messages in total, from every sender, before it answers, so the first
requested tick consumes them; the reply adds `actions_received`, the sim's
count. It waits at most 5 seconds, then answers with an error and queues no
tick. Without the field the sim answers `{"status": "ok"}` and does not wait.
`openreward/zmq_bridge.py` sends the field on every request.

### advance_ticks and observations

The sim answers `advance_ticks` before it runs the ticks, then runs them in
the same pass of its loop, up to 64 at a time; a longer request continues in
the next pass, and control requests are answered in between. A snapshot or
restore asked for while ticks are pending is refused, as before.

`observe` (optional) says which of the requested ticks publish the agents'
observations. `"every"`, the default, publishes every tick. `"last"` publishes
only the last requested tick, and every tick from the one the episode ends on,
so a client stepping several ticks at a time still receives the terminal
tick's views. The sim builds every tick's observations either way, so the
world, the random streams, the global state, the spectator stream and the logs
are the same; only the observation messages of the skipped ticks are not
sent. Anything an agent sees on one tick only, such as a delivered message,
is then not received for the skipped ticks. `openreward/python_api.py` uses
`"last"` when it steps more than one tick per call.

## EpisodeInfo

The `episode` object in the `register` and `info` replies, as JSON:

```
{
  "tick_rate": f32,                 // ticks per second of wall time under --realtime
  "realtime_lock": bool,
  "max_ticks": u64 | null,
  "required_actions": [string] | absent, // includes "interact" on episodes with authored controls
  "mode": "endurance" | "extraction" | "scenario",
  "extraction": {"extraction_tick": u64, "required_heat_cells": u32,
                 "required_fuel_rods": u32, "required_filter_compound": u32} | null,
  "scenario_criteria": [ScenarioCriterion] | null,
  "zones": [{"zone_id": u32, "position": {"x": f32, "y": f32},
             "initial_terrain": string, "initial_thaw_level": f32,
             "name": string}],   // name only when the config sets one
  "routes": [{"route_id": u32, "zone_a": u32, "zone_b": u32,
              "initial_traversable": bool, "base_traversal_cost": f32,
              "length": f32, "initial_terrain": string,
              "interaction_gate": bool | absent}],
  "thaw_centers": [{"position": {"x": f32, "y": f32}, "intensity": f32}],
  "outpost": {
    "zone_id": u32, "position": {"x": f32, "y": f32}, "initial_integrity": f32,
    "thermal":   {"initial_buffer": f32, "buffer_max": f32, "drain_rate": f32},
    "power":     {"initial_buffer": f32, "buffer_max": f32, "drain_rate": f32},
    "biofilter": {"initial_buffer": f32, "buffer_max": f32, "drain_rate": f32},
    "processing_slots": u32,
    "raw_cache_slots": u32 | absent,
    "maintenance_enabled": true | absent,
    "raw_cache_unit_capacity": u32 | absent
  },
  "agent_count": u32,
  "spawn_zone": u32,
  "initial_energy": f32,
  "max_energy": f32,
  "energy_regen_rate": f32,
  "perception_range": f32,
  "fogged_seat_present": bool,  // optional on per-seat sight configs; no ranges disclosed
  "inventory_slots": u32,           // shared default; opt-in seats may differ
  "bandwidth_budget": {"max": u32, "refill_per_tick": u32,
                       "refill_every_ticks": u32,
                       "delivery_delay_ticks": u32,
                       "drop_chance": f32,
                       "range_limit": f32,  // optional cap; absent means no cap
                       "payload_corruption_chance": f32},  // absent means 0
  "resource_types": ["GeothermalOre", "CryoCrystal", "XenofloraSample"],
  "params": {
    "gather_range": f32, "interact_range": f32, "build_range": f32,
    "gather_duration": u32, "process_duration": u32,
    "build_duration_field_station": u32, "build_duration_comm_relay": u32,
    "repair_duration": u32, "repel_duration": u32,
    "base_move_cost": f32, "base_gather_cost": f32, "base_process_cost": f32,
    "base_build_cost": f32, "base_repair_cost": f32, "base_repel_cost": f32,
    "comm_base_range": f32, "movement_speed": f32,
    "stalker_speed_multiplier": f32, "stalker_pursuit_grace_ticks": u64,
    "exposure_threshold": f32, "exposure_decay_rate": f32,
    "repel_threshold": u32, "repel_window": u64,
    "tick_compression": f32,        // multiplier on the sim's fixed per-tick rates, default 1.0
    "carried_raw_decay_ticks": u64, // only present when raw cargo loses one unit per interval
    "extraction_pollution_per_gather": f32, // only present when ore extraction pollutes its zone
    "xenoflora_pollution_loss_per_tick": f32, // only present when pollution erodes living stock
    "xenoflora_pollution_regen_penalty": f32, // only present when pollution suppresses regrowth
    "processing_pollution_per_unit": f32, // only present when processing creates pollution
    "extraction_pollution_spread_per_tick": f32, // only present when pollution spreads between connected zones
    "pollution_signal_loss": f32 // only present when pollution reduces radio range
  },
  "perception_noise_range": f32,    // absent means perception_range
  "tech_tree": {"schema_version": 1, "nodes": [TechNode]} // only on opt-in research episodes
}
```

The pollution settings are opt-in and absent by default. Spread, signal loss,
processing pollution, xenoflora stock loss, and the xenoflora growth penalty
require `extraction_pollution_per_gather`.
`processing_pollution_per_unit` adds that much local pollution for every unit
successfully produced. Spread moves its configured fraction to route-connected
neighboring zones each tick. Signal loss reduces radio range according to
pollution in the sending scientist's zone, alongside existing biosphere
interference; the shared shortest-route range floor still applies. The same
effective range controls both the offered teammate list and message delivery.
See the [pollution creator guide](reboot/platform_e4_extraction_pollution.md)
for the settings and runnable examples.

An episode may set `agents.movement_speed_multipliers = [1.0, 2.0]` in
scientist ID order. The list must include exactly one finite multiplier in
`[0.25, 4.0]` per scientist. The sim multiplies `params.movement_speed` by
that scientist's entry. Exhaustion still halves the resulting speed. The
registration reply retains the common base speed and does not reveal the
per-seat list. Each scientist receives its own configured speed in
`own_movement_speed` on its observation; legacy episodes omit that field.

An episode may set `agents.gather_speed_multipliers = [1.0, 2.0]` in
scientist ID order. The list must contain one finite multiplier in
`[0.25, 4.0]` per scientist. A Gather takes
`max(1, ceil(params.gather_duration / multiplier))` ticks after its start;
other action durations and Gather energy cost are unchanged. Each scientist
receives only its own resulting duration in `own_gather_duration_ticks`.
Legacy episodes omit the field and retain the shared Gather duration.

An episode may set `agents.process_speed_multipliers = [1.0, 2.0]` in
scientist ID order. The list must contain one finite multiplier in
`[0.25, 4.0]` per scientist. At normal power, Process starts with
`max(1, ceil(params.process_duration / multiplier))` ticks of work. The
existing power-offline slowdown still applies. Each scientist receives only
its own normal-power value in `own_process_duration_ticks`; other action
durations and Process energy cost are unchanged. Legacy episodes omit this
field and retain the shared duration.

Episodes can schedule temporary travel slowdowns on selected routes with
`[map] [[map.route_storms]]`. Each schedule names `route_ids`, inclusive
`start_tick`, exclusive `end_tick`, and `slowdown_multiplier` in `(1, 4]`.
Overlapping slowdowns on the same route are rejected. During an active storm,
movement speed on that route is divided by the multiplier, including for an
ongoing crossing. The visible route reports the resulting
`movement_speed_multiplier` (for example, `0.5` for a `2.0` slowdown) and
`slowdown_ends_at_tick`; both fields are absent outside an active interval.
See the [route-storm creator guide](reboot/route_storms.md) and its runnable
episode at `episodes/route_storm_dev.toml`.

An episode may schedule zone and route effects under `[weather]`.
`[[weather.events]]` uses inclusive `start_tick` and exclusive `end_tick`, and
can configure `energy_regen_multiplier`, `energy_drain_per_tick`,
`resource_regrowth_multiplier`, `comm_range_multiplier`,
`travel_speed_multiplier`, or `pollution_delta_per_tick`.
`energy_drain_per_tick` is an additive loss applied
to each scientist in that zone per active tick; overlapping drains add, and
the value must be from 0 to 100 for each event. Pollution deltas must be
nonzero and between -0.25 and 0.25 per tick, and require extraction pollution
to be enabled. A positive delta adds pollution; a negative delta removes it.
Zone effects use
`zone_id` (the outpost by default); route effects list existing `route_ids`.
Each multiplier is from 0 to 4;
overlapping multipliers multiply and the combined value is capped at 4.
Scientists see `weather_active: true` only on currently visible affected zones.
When an active visible zone has a positive drain, its
`weather_energy_drain_per_tick` reports the current summed loss per tick. It is
omitted when no drain is active, when the sum is zero, or when the zone is not
visible. Neither this field nor `weather_active` reports future schedules.
When weather changes pollution, a visible zone's existing pollution value
reflects the result; future changes and unseen pollution remain hidden.
Visible routes report their current effective speed and the next scheduled
change. Weather's communication multiplier changes the same available-teammate
list used by message delivery. Resource nodes opt in to weather-sensitive
regrowth with `weather_regrowth_multiplier`. See the
[scheduled weather guide](reboot/scheduled_weather_effects.md) and
`episodes/cold_snap_dev.toml`.

Episodes can schedule one-shot disaster effects after a tick or supported
world condition. The `structure_damage` effect names existing zones and a
`damage_fraction` from greater than zero through one; each structure in those
zones loses that fraction of its maximum health. Destroyed structures stop
operating and can be repaired through the normal action. The event is filtered
to seats that can see an affected zone. See the
[quake guide](reboot/quake_structure_damage.md) and its playable
[repair mission](../episodes/quake_repair_dev.toml).

The `when_agent_in_zone` trigger fires once when any scientist is present in
its configured existing zone. It can warm a frozen zone, reveal a resource
deposit, start a threat, or run another supported event effect; use it in
`all_of` when arrival should combine with other world conditions. See the
[ridge discovery mission](../episodes/exploration_reveals_crystal_dev.toml)
and [creator guide](reboot/exploration_triggered_events.md).

An episode may set `agents.inventory_slots_by_agent = [1, 3]` in scientist ID
order. The list must contain exactly one integer from 1 through 16 per
scientist. When absent, every scientist uses `agents.inventory_slots` as
before. The acting scientist sees its actual capacity as the length of
`self_state.inventory`; registration still reports the shared default and
does not disclose the per-seat list. Gather refuses a full inventory, so a
scientist with more slots can carry more stacks back on one trip. Teammate
observations do not include another scientist's inventory or capacity.

An episode may set `agents.perception_ranges = [160.0, 20.0]` in scientist
ID order. The list must contain one finite value in `[1, 10000]` per
scientist. When absent, every scientist uses `agents.perception_range`.
Each scientist's visibility, resource estimates, local events and
`can_publish_route` offers use its own range. The registration reply reports
only whether a per-seat episode has any fogged seat, so the runner can hide
its global node directory without revealing a teammate's range. Each
scientist receives only its own configured value as
`own_perception_range`; power loss still multiplies effective visibility by
0.75.

`ScenarioCriterion` is tagged by `type`: `survive_ticks {ticks}`,
`maintain_throughput {min_rate, for_ticks}`, `detect_corruption
{max_latency_ticks}`, `recover_from_plague {resource_type, recovery_ticks}`,
`repel_leviathan {max_ticks}`, `complete_research {node_ids}`,
`complete_any_research {node_ids}`, `deliver_item_quantity {item, quantity}`,
`build_structure {structure, zone_id}`, `clean_zone_pollution {zone_id,
max_level}`, `maintain_structure_health {structure, zone_id,
min_health_fraction}`, or `any_of {criteria}`. Research criteria
require an opt-in tech tree and deposit-triggered nodes. `complete_research`
requires every named node to be committed and rejects incompatible choice
branches. `complete_any_research` requires at least two distinct alternatives
and passes when any named node is committed.
`deliver_item_quantity` accepts `HeatCell`, `FuelRod`, or `FilterCompound` and
a positive quantity. It counts cumulative successful deposits into outpost
buffers, excluding extraction-depot and spoiled deposits. All criteria are
judged at the scenario deadline unless the episode sets
`scenario.end_on_success` (below). See the runnable
[FuelRod delivery episode](../episodes/deliver_goods_dev.toml).
`build_structure` accepts an existing buildable type (`FieldStation` or
`CommRelay`) and a `zone_id` present in the episode map. It passes when that
team has built the named structure in that zone by the deadline. The runnable
[relay-building episode](../episodes/build_relay_dev.toml) shows the criterion.
`any_of {criteria}` accepts two or more goals of any kind and passes when at
least one is met. Each alternative is validated as it would be at the top
level. Two combinations are refused at load: `survive_ticks` inside a group
(it holds at the deadline whatever the team does, so it would decide the group
by itself) and an `any_of` inside an `any_of` (list every alternative in one
group). Separate top-level criteria are still all required. The
`scenario_structure_health_progress` and `scenario_pollution_progress` fields
include goals inside a group. The human seat's mission panel has no wording
for `maintain_throughput`, `recover_from_plague` or `complete_any_research`:
it leaves such a goal out, and leaves out a whole group that holds one rather
than show part of a choice.

Goals about events are not met when the event never happened.
`detect_corruption` is not met without a corruption onset; with one, it is
met when the team has survived `max_latency_ticks` past the first onset. It
measures no detection. It is refused at load unless `corruption.base_rate` is
above 0 or the episode has a corruption schedule that is not a dry run.
`recover_from_plague` is not met unless a plague on `resource_type` fired and
the team's delivery rate recovered within `recovery_ticks` of it. The rate is
deliveries over the last 60 ticks, and it has recovered at the first tick, 60
or more after the plague, where it is at least 80% of the rate when the plague
fired; only deliveries made after the plague count, so the earliest possible
recovery is 60 ticks after it. A team that delivered nothing in the 60 ticks
before the plague has no rate to recover and does not meet the goal. The goal
is refused at load unless an enabled disaster has a plague effect on that
resource and `recovery_ticks` is at least 60. `repel_leviathan {max_ticks}` is
met when some leviathan was repelled within `max_ticks` of its own spawn; each
spawn is tracked separately, so a later spawn does not shorten an earlier
repel. Every `maintain_throughput` goal keeps its own run of consecutive ticks
at or above its `min_rate` and is met once that run has reached `for_ticks`.

`[scenario] end_on_success = true` (default `false`) ends the episode with
outcome `win` at the first tick where every top-level goal is decided as met,
through the same scoring and episode-end path as the deadline. A goal is
decided when it is met and later play cannot undo it:

| Goal | Decided before `max_ticks` |
|------|----------------------------|
| `deliver_item_quantity`, `build_structure`, `complete_research`, `complete_any_research`, `repel_leviathan` | when met |
| `survive_ticks {ticks}` | at tick `ticks` |
| `maintain_throughput` | the tick after a run of `for_ticks` is complete |
| `recover_from_plague` | the tick after the delivery rate has recovered |
| `maintain_structure_health`, `clean_zone_pollution`, `detect_corruption` | never; judged only at `max_ticks` |
| `any_of` | when an alternative from the rows above is decided |

The end check of a tick runs before that tick's deliveries are counted, so the
two delivery-rate goals end the episode one tick after the tick that completes
them: a `maintain_throughput` run held from the first tick ends the episode at
tick `for_ticks + 1`, and a plague at tick `T` can end it at `T + 61` at the
earliest. `detect_corruption` never ends the episode early because it is met
by time passing after an onset the team is not told about: an early win would
reward waiting and reveal the onset.

The loader refuses `end_on_success` when the mission has no goals or when a
top-level goal can never be decided early (one of the three goals judged only
at `max_ticks`, or a group made only of them). Without the flag nothing changes: goals are judged
once, at `max_ticks`. The flag is not part of `EpisodeInfo`.
See the
[alternate-goals episode](../episodes/alternate_scenario_goals_dev.toml) and
[scenario authoring guide](reboot/alternate_scenario_goals.md).
`clean_zone_pollution` requires pollution to be enabled and the named zone to
finish at or below `max_level`. Its seat-filtered `scenario_pollution_progress`
field reports current and maximum pollution for target zones visible to that
seat; hidden zones are omitted. See the
[pollution-cleanup episode](../episodes/pollution_cleanup_goal_dev.toml).
`maintain_structure_health` accepts the same structure and zone and a
`min_health_fraction` greater than 0 and at most 1. It passes when at least one
matching structure exists and the healthiest one meets the threshold at the
deadline. The `scenario_structure_health_progress` observation field reports
the current best health fraction and threshold as public team progress. Every
scientist receives it, even when the target zone is outside their visible area.
The runnable
[structure repair episode](../episodes/structure_repair_dev.toml) includes a
scheduled fauna threat and both goals.

An opt-in resource spawn can set `recovery_pulse = { interval_ticks = N,
amount = Q }` with positive `N` and finite positive `Q`. It requires
`regen_rate = 0`. At global ticks divisible by `N`, the node gains `Q` up to
`quantity_max`, including from zero. Plague conversion clears the pulse.

For continuous recovery that changes with time, a resource spawn can instead
set `seasonal_regrowth = { period_ticks = N, multipliers = [A, B, ...] }` and a
finite positive `regen_rate`. The list accepts two to eight multipliers. Each
season lasts `N` global ticks: ticks 1 through `N` use the first value, ticks
`N+1` through `2N` use the second, and the cycle continues in order before
repeating. Multipliers must be finite and nonnegative, and at least one must
permit growth. A depleted node gains `regen_rate * current_multiplier` each
tick, up to `quantity_max`. Seasonal regrowth and `recovery_pulse` cannot be
combined. A visible node exposes `season_period_ticks` and its current
effective `regen_rate`. For a two-season schedule, `season_multipliers` keeps
its original two-value shape. For a longer schedule, it carries the first two
values for older clients, and the appended optional `season_cycle_multipliers`
field contains the full ordered cycle. New clients should prefer
`season_cycle_multipliers` when it is present. Seasonal fields are absent on
ordinary nodes except their usual base `regen_rate`. The schedule uses the saved global tick,
so a restored episode continues in the same season. Plague conversion clears
the schedule. Try the opt-in
[`four_seasons_dev.toml`](../episodes/four_seasons_dev.toml) example; it is a
mechanic demonstration, not a certified ecology scenario.

When `extraction_pollution_per_gather` is enabled, `[params]` may also set
`xenoflora_pollution_regen_penalty = P` with `0 < P <= 1`. A xenoflora node's
continuous recovery per tick is its base `regen_rate`, multiplied first by
the current season multiplier if present, then by
`max(0, 1 - P * zone_pollution)`. Ore and cryo nodes are unaffected.
The acting scientist sees the resulting rate only for visible nodes in
`visible_resources.regen_rate`; a zone's pollution remains visible only in
`visible_zones`. The option is absent by default.

`xenoflora_pollution_loss_per_tick = L` applies a second ecological effect.
Each tick, a Xenoflora node loses the fraction `L * zone_pollution` of its
current stock, after regrowth. This can make a polluted patch shrink despite a
positive growth rate. Other resource types are unaffected.

`[params]` may also set `extraction_pollution_decay_per_tick = D` with
`0 < D <= 1` when extraction pollution is enabled. At the start of each
resource tick, every polluted zone loses `D` pollution, floored at zero.
This happens before xenoflora recovery; completed Gather actions later in
the tick can add or remove pollution before biofilter drain. Without this
option, pollution persists until xenoflora is gathered. The existing
seat-filtered zone pollution and node recovery fields show the result.

An opt-in research `TechNode` has `id`, `prerequisites`, `trigger`, optional
`choice_group`, optional legacy `effect`, an optional list of `effects`, and
optional `hide_effect_until_commit`.
When `hide_effect_until_commit` is true, scientist registration marks the node
as hidden and omits its effect details until commitment. The first successful station deposit
among a choice group's eligible nodes commits that group permanently. The
sample graph in `episodes/tech_choice_dev.toml` uses `heat_cell` and
`fuel_rod` station-deposit triggers and `drain_multiplier` effects.
After a hidden-effect node commits, every scientist's observation includes its
actual effect in `research_revealed_effects`; the field remains available after
snapshot restore. Spectator registration retains the complete research graph.
See [Hidden research outcomes](reboot/hidden_research.md) for a runnable choice.
An opt-in `unlock_recipe` effect names an existing nondefault geothermal
`recipe_id` and requires `params.geothermal_fuel_recipe = true`. Its Process
choice appears in `can_process.recipes` only after the node commits; an
explicit request before then fails. The default heat-cell recipe is unchanged.
An `unlock_structure` effect names `FieldStation` or `CommRelay`. The
`can_build.buildable` entry reports `unlocked: false` until its node commits,
and the simulator rejects a locked build request without consuming materials.
An unlocked entry omits `unlocked`; older messages therefore continue to mean
that the listed structure is available. See the runnable
[research structure unlock example](reboot/research_structure_unlock.md).
Structure unlocks cannot be combined with `hide_effect_until_commit`, because
the seat's build offers expose availability.
A `resource_spread_multiplier` effect names a configured resource type that has
at least one `[resources.spread]` site. Its multiplier scales seasonal spread
after the node commits, stacks up to four, and can be zero to pause that
resource's spread. The node does not bypass the site's interval, source stock,
route, access, or capacity rules. See the
[research and colony example](../episodes/research_colony_spread_dev.toml) and
[guide](reboot/resource_colony_spread.md#let-a-research-choice-change-dispersal).

## Observation

One per agent per tick on the obs socket:

```
{
  "tick": u64,
  "sim_time": f64,
  "self_state": {
    "position": {"x": f32, "y": f32},
    "velocity": {"x": f32, "y": f32},
    "energy": f32, "max_energy": f32, "is_exhausted": bool,
    "location": {"kind": "in_zone", "zone_id": u32}
              | {"kind": "on_route", "route_id": u32, "progress": f32},
    "current_zone": u32,            // on a route: the zone the agent last left
    "zone_terrain": string, "zone_thaw_level": f32, "zone_biosphere_activity": f32,
    "bandwidth_remaining": u32,
    "biosphere_exposure": f32,
    "corruption_phase": string,
    "inventory": [{"slot_index": u32, "item_type": string | null,
                   "quantity": u32, "quality": f32}]
  } | null,
  "own_movement_speed": f32 | absent, // own configured speed before exhaustion
  "own_perception_range": f32 | absent, // own configured sight before power loss
  "own_gather_duration_ticks": u32 | absent, // own effective Gather duration
  "own_process_duration_ticks": u32 | absent, // own Process duration at normal power
  "scenario_item_progress": [{"item": "HeatCell" | "FuelRod" | "FilterCompound",
                               "delivered": u32, "required": u32}] | absent,
                                      // team-wide counts for delivery goals
  "scenario_structure_progress": [{"structure": "FieldStation" | "CommRelay",
                                    "zone_id": u32, "built": bool}] | absent,
                                      // team-wide build status for scenario goals
  "scenario_pollution_progress": [{"zone_id": u32,
                                    "current_level": f32, "max_level": f32}] | absent,
                                      // only visible zones targeted by cleanup goals
  "last_action_outcome": {
    "action_submitted": {"action_type": string, "target": u64 | null},
    "action_executed":  {"action_type": string, "target": u64 | null},
    "result": string,               // "success", "started", "pending", "failed_precondition",
                                    // "interrupted", "deflected", "invalid", "exhausted"
    "detail": string | null,
    "outcome_tick": u64,            // the tick this outcome was last updated
    "interrupted_prior": {"kind": string, "ticks_elapsed": u32,
                          "cause": "redispatch" | "sim"}   // only on the tick of an interrupt
  } | null,
  "available_actions": {
    "can_move": bool,
    "can_interact": [{"interaction_id": u32, "name": string,
                       "description": string, "zone_id": u32,
                       "position": {"x": f32, "y": f32},
                       "interaction_range": f32, "cost_item": string | absent,
                       "available": bool, "unavailable_reason": string | absent}], // omitted when empty
    "can_gather":  [{"node_id": u64, "resource_type": string, "position": {x, y},
                     "estimated_quantity": f32, "estimated_quality": f32}],
    "can_process": [{"station_id": u64, "position": {x, y}, "open_slots": u32,
                     "processable_inventory_slots": [u32]}],
    "can_deposit": [{"target_id": u64, "target_type": "outpost" | "extraction_depot",
                     "position": {x, y}, "accepts": [string],
                     "depositable_inventory_slots": [u32]}],
    "can_store_raw": [u32],        // optional inventory slots at the outpost
    "can_take_raw": [u32],         // optional occupied cache slots at the outpost
    "can_give_raw": [{"agent_id": u32, "position": {x, y},
                      "raw_inventory_slots": [u32]}], // optional nearby teammate choices
    "can_maintain": ["Thermal" | "Power" | "Biofilter"], // optional local choices
    "can_repel": {"in_leviathan_zone": bool, "leviathan_zone": u32 | null,
                  "current_repel_points": u32, "repel_threshold": u32,
                  "ticks_remaining_in_window": u32 | null} | null,
    "can_send_message": {"bandwidth_remaining": u32, "agents_in_comm_range": [u32]} | null,
    "can_set_team_marker": {"ttl_ticks": u64, "max_text_bytes": 64} | absent,
    "can_publish_route": [u32], // optional IDs visible to this scientist
    "can_build": {"has_materials": bool, "material_quantity": u32,
                  "buildable": [{"structure_type": string, "material_cost": u32,
                                 "material_item": string | absent,
                                 "can_afford": bool,
                                 "unlocked": bool | absent,
                                 "duration_ticks": u32 | absent}]} | null,
    "can_repair": [{"structure_id": u32, "structure_type": string,
                    "position": {x, y}, "health_fraction": f32}]
  },
  "scenario_structure_health_progress": [{"structure": string,
      "zone_id": u32, "present": bool, "health_fraction": f32,
      "required_fraction": f32}] | absent,
  "visible_agents": [{"agent_id": u32, "position": {x, y},
                      "apparent_action": string, "is_exhausted": bool}],
  "visible_zones": [{"zone_id": u32, "terrain": string, "thaw_level": f32,
                     "biosphere_activity": f32, "has_leviathan": bool, "noise_level": f32,
                     "extraction_pollution": f32, // pollution only in opt-in episodes
                     "weather_active": true, // active weather in this visible zone
                     "weather_energy_drain_per_tick": f32}], // active positive drain, if any
  "visible_routes": [{"route_id": u32, "zone_a": u32, "zone_b": u32,
                      "traversable": bool, "terrain": string, "thaw_level": f32,
                      "movement_speed_multiplier": f32, // during route weather
                      "slowdown_ends_at_tick": u64}], // next scheduled speed boundary
  "visible_resources": [{"node_id": u64, "position": {x, y}, "resource_type": string,
                         "estimated_quantity": f32, "estimated_quality": f32,
                         "accessible": bool, "being_gathered_by": u32 | null,
                         "zone_id": u32, "quantity_max": f32, "regen_rate": f32,
                                      // current effective recovery rate
                         "recovery_interval_ticks": u64, "recovery_amount": f32,
                         "season_period_ticks": u64,
                         "season_multipliers": [f32, f32],
                         "season_cycle_multipliers": [f32, ...]}],
  "visible_fauna": [{"fauna_id": u32, "position": {x, y}, "current_zone": u32,
                     "fauna_type": string, // built-in type or configured species ID
                     "behavior_state": string, "apparent_target": u32 | null}],
  "visible_structures": [{"structure_id": u32, "position": {x, y},
                          "structure_type": string, "health_fraction": f32,
                          "operational": bool}],
  "raw_cache": {"slots": [{"slot_index": u32, "item_type": string | null,
                             "quantity": u32, "quality": f32}]} | absent,
  "base_status": {
    "integrity": f32,
    "thermal":   {"buffer": f32, "buffer_max": f32, "health": f32, "operational": bool},
    "power":     {"buffer": f32, "buffer_max": f32, "health": f32, "operational": bool},
    "biofilter": {"buffer": f32, "buffer_max": f32, "health": f32, "operational": bool},
    "contamination_level": f32,
    "processing_station": {"total_slots": u32, "occupied_slots": u32, "operational": bool},
    "extraction_depot": {"heat_cells": {"stored": u32, "required": u32},
                         "fuel_rods": {"stored": u32, "required": u32},
                         "filter_compound": {"stored": u32, "required": u32},
                         "ticks_until_extraction": u64} | null
  },
  "messages": [{"sender": u32, "tick": u64, "payload": MessagePayload}],
  "events": [object],               // disaster and sim events since the last tick;
                                    // tech_committed has data.node and data.agent
  "message_receipts": [MessageReceipt],  // absent when this agent sent nothing this tick
  "team_markers": [{"owner": u32, "zone_id": u32, "text": string,
                    "updated_tick": u64, "age_ticks": u64,
                    "ticks_remaining": u64}], // absent when the opt-in board is empty
  "shared_routes": [{"owner": u32, "route": VisibleRoute,
                     "updated_tick": u64, "age_ticks": u64,
                     "ticks_remaining": u64}], // dated reports; absent when empty
  "research_unlocked": [string],  // committed team nodes; absent without a tech tree
  "own_comm_range": f32, // optional; effective range in meters while research extends it
  "research_revealed_effects": [  // present when the tech tree has hidden effects
    {"node_id": string, "effects": [object]}
  ], // team-visible after commitment; remains visible on later ticks
  // These fields appear only on a config with a corruption schedule:
  "station_log": [{"tick": u64, "agent_id": u32, "item": string, "quantity": u32,
                   "subsystem": "thermal" | "power" | "biofilter",
                   "buffer_before": f32, "buffer_after": f32,
                   "buffer_max": f32}],     // the last 8 deposits; buffer fields
                                            // absent under station_log_detail = "deposits"
  "quarantined_until": [{"agent_id": u32, "until_tick": u64 | null}]
}
```

and in `available_actions`, on the same configs:

```
"can_quarantine": {"targets": [u32], "file_ticks": u32, "duration_ticks": u64} | absent
```

Notes:

- `self_state` is null before the agent entity is spawned, and
  `last_action_outcome` is null on the first observation.
- `available_actions` lists what the agent can do right now, with the ids an
  action needs. Use it rather than recomputing ranges.
- `scenario_item_progress` is public team progress and appears only when the
  episode has a `deliver_item_quantity` criterion.
- `scenario_structure_progress` is public team progress and appears only when
  the episode has a `build_structure` criterion. The result is derived from
  structures currently present in the named zone and persists through restore.
- A development content registry overrides a building's episode duration only
  when its building entry sets `override_episode_duration = true` and a positive
  `duration_ticks`. The resolved time appears in registration `params` and the
  acting scientist's `can_build.buildable` row. Default episodes omit that row field.
- When a research tree gates a built-in structure, its `can_build.buildable`
  row includes `unlocked: false` until the relevant research is committed.
- When committed research extends radio range, `own_comm_range` reports the
  scientist's effective range in meters. The `can_send_message` recipient list
  is authoritative; message delivery uses the same calculated range.
- `can_build.buildable.material_item`, when present, names the item consumed
  for that structure; `material_cost` is its required quantity. The default
  `building_material` value is omitted for wire compatibility. `has_materials`
  and `material_quantity` cover the distinct construction items named by the
  offered structures.
- A development content registry may set a newly built field station's
  `processing_slots` to 2 through 16. Its `can_process.open_slots` then reports
  the acting scientist's currently free station capacity and omits a full station.
- Resource estimates carry perception noise, drawn from the perception stream.
- `recovery_interval_ticks` and `recovery_amount` appear only on visible nodes
  configured for pulsed recovery. They are absent on legacy nodes.
- `action_executed` differs from `action_submitted` when corruption deflected the
  action (`result: "deflected"`).
- `outcome_tick` changes whenever an outcome resolves, so two identical failures
  in a row are still distinguishable.
- `messages` holds the messages delivered to this agent on this tick only. A
  client that reads a later observation does not see them again, so keep them
  as they arrive (`openreward/zmq_bridge.py` keeps an unread queue per agent).
- On `[team_markers]` episodes, each scientist can publish one 1-64 byte note
  from its current zone. The note is shared with every teammate regardless of
  perception or comm range, ages on each tick and expires after `ttl_ticks`.
  Its zone is the author's own zone at placement, not a report of hidden world
  state. The board is absent in legacy episodes and is never in global state
  or the spectator stream.
- On `[shared_routes]` episodes, `PublishRoute` can copy one route from the
  acting scientist's current visible routes to the team board. Teammates see
  that dated route state even outside sight range. The board does not refresh
  from hidden truth, expires entries after `ttl_ticks`, and holds at most
  `max_entries` routes.
- Fields added after the first release (`message_receipts`,
  `refill_every_ticks`, `perception_noise_range`, the score's
  `total_messages_attempted`, and the optional `station_log`, `quarantined_until`
  and `can_quarantine`, plus `tech_tree` on registration and
  `research_unlocked` on observations) are left out when
  they hold their old value, so a
  run that sends no message and sets no new config field encodes exactly as
  before. Opt-in episodes with variable observation fields use named
  MessagePack maps as described above; default observations keep their
  positional encoding.
- On a config with a corruption schedule (`[[corruption.schedule]]` or
  `[corruption.schedule_draw]`, `docs/reboot/p4_design.md`) no scientist is
  told who is corrupted, itself included: `corruption_phase` reads
  `"hidden"` and `biosphere_exposure` 0 for every scientist. The station
  log and the quarantine list are public and not fogged.

## Actions

Send one action message per decision on the act socket. The action replaces the
agent's current one; submitting a different action cancels an action in progress.
Sending nothing leaves the current action running. Multi-tick actions and their
costs are described in `docs/rulebook.md`.

```
"Noop"
{"Move": {"target": {"x": 100.0, "y": 50.0}}}
{"Interact": {"interaction_id": 1}}                  // ID from available_actions.can_interact
{"Gather": {"resource_node": 42}}                       // node_id from can_gather
{"Process": {"input_slot": 0, "station": 0}}             // station_id from can_process
{"Process": {"input_slot": 0, "station": 0, "building_material": true}}
{"Deposit": {"target": 0, "slot": 1}}                    // target_id from can_deposit
{"StoreRaw": {"slot": 0}}                               // raw slot from can_store_raw
{"TakeRaw": {"cache_slot": 0}}                          // occupied slot from can_take_raw
{"GiveRaw": {"target": 1, "slot": 0}}                   // teammate and carried slot from can_give_raw
{"Build": {"structure_type": "FieldStation", "position": {"x": 50.0, "y": 30.0}}}
{"Repair": {"target": 5}}                                // structure_id from can_repair
{"Maintenance": {"subsystem": "Power"}}                 // name from can_maintain
{"Repel": {"zone": 2}}                                   // the leviathan's zone
{"Quarantine": {"target": 2}}                            // a scientist id from can_quarantine
{"SendMessage": {"message": {"sender": 0, "tick": 100, "payload": MessagePayload},
                 "target": {"Agent": 1}}}                // or "target": "Broadcast"
{"SetTeamMarker": {"text": "supply route open"}}       // opt-in team board
{"PublishRoute": {"route_id": 4}}                    // opt-in shared map
```

The OpenReward environment exposes `set_team_marker(agent_id, text)` on the
same opt-in board; it rejects the call when the scientist cannot place one.

`SendMessage`, `SetTeamMarker`, and `PublishRoute` do not replace the
scientist's current movement or work action. A marker update
resolves as a success or invalid action outcome on the tick it is read, and
replaces that scientist's previous marker if accepted. A quarantined scientist
cannot update its marker. `SendMessage` leaves the current action, its outcome
and its timestamp alone, so a
move or gather in progress continues, and any number of messages may be sent in
one tick. The sim overwrites `sender` and `tick` with the sending agent and the
tick it reads the message. A message read on tick t is checked and charged on
tick t. By default it is delivered on tick t and appears in the recipients'
`messages` for tick t. With `agents.bandwidth.delivery_delay_ticks = D` (1 to
120), an accepted message is queued and arrives on tick t + D. Its sender
position and effective range are fixed at send time; recipient positions are
checked at arrival. An opt-in positive `agents.bandwidth.range_limit` caps the computed range;
direct sends beyond it get a charged `out_of_range` receipt and broadcasts
reach only scientists inside it. The sender's observation for tick t carries one
`MessageReceipt` per message, in the order they were read:

```
{"tick": u64, "target": {"Agent": u32} | "Broadcast", "kind": string,
 "cost": u32, "status": string, "delivered_to": [u32],
 "delivered_at_tick": u64 | absent}
```

| status | charged | meaning |
|---|---|---|
| `delivered` | on send | `delivered_to` lists the recipients; a broadcast may reach none |
| `out_of_range` | on send | the targeted agent was beyond comm range |
| `dropped` | on send | opt-in loss of an otherwise deliverable message; no recipient inbox changes |
| `corrupted` | on send | recipients in `delivered_to` received `Garbled` instead of the sender's payload |
| `queued` | yes | accepted for delayed delivery; final receipt arrives on the delivery tick |
| `no_bandwidth` | no | the remaining budget did not cover the cost |
| `too_long` | no | the payload's text is over 120 bytes |
| `invalid_target` | no | the target is the sender or no such agent |
| `invalid_payload` | no | `Garbled` is a recipient-only payload |
| `quarantined` | no | the sender is quarantined (only on configs with a corruption schedule) |

`cost` is the bandwidth charged by that receipt, 0 for a refused message or a
delayed message's final receipt. The checks
run in the order `quarantined`, `invalid_target`, `invalid_payload`, `too_long`,
`no_bandwidth`. The score counts
every message the sim read as `total_messages_attempted` and the charged ones
as `total_messages_sent`; the metrics log's `messages_sent` counts charged ones.
For a delayed message, the sender also receives a final `delivered`, `dropped`,
`corrupted`, or `out_of_range` receipt on tick t + D. Its `tick` remains the send tick,
`delivered_at_tick` is the delivery tick, and `cost` is 0 because the charge
appeared on the `queued` receipt. The spectator stream records a
`message_delivery` event at that exact tick.
Messages still queued after the final episode tick do not arrive. A target
scientist missing from the world at arrival receives nothing; its final
receipt is `out_of_range`. A disconnected controller does not remove its
scientist from the world.

Structure types are `FieldStation` and `CommRelay`. A processing station has a
fixed number of slots; `Process` at a station with no open slot fails with
`failed_precondition`. An action that fails to parse sets the agent's outcome to
`invalid` with the parse error in `detail`.

`MessagePayload` variants and their base bandwidth costs:

```
{"ResourceSighting": {"position": {x, y}, "resource_type": string, "quantity": f32}}
{"ThreatAlert": {"position": {x, y}, "fauna_count": u32}}
{"PositionReport": {"position": {x, y}, "current_action": string}}
{"RoleDeclaration": {"role": string}}
{"CoordinationRequest": {"task": string, "position": {x, y}, "needed_agents": u32}}
{"CoordinationAck": {"request_id": u32, "eta_ticks": u32}}
{"InventoryReport": {"contents": [["HeatCell", 3], ["FuelRod", 1]]}}
{"Warning": {"target_agent": u32, "reason": string}}
{"Intent": {"zone_id": u32, "resource_type": string | null, "eta_ticks": u32}}
{"Note": {"text": string}}
{"FaunaAlert": {"zone_id": u32, "fauna_type": "leviathan" | "stalker" | "grazer"}}
{"Rally": {"zone_id": u32, "at_tick": u64}}
{"Suspect": {"agent": u32, "reason_code": "spoiled_deposit" | "drain_at_station" | "idle" | "other"}}
```

The recipient-only payload `"Garbled"` can appear in an inbox when optional
channel corruption occurs. Sending it directly is refused as `invalid_payload`.

A ping (protocol 0.11.0) is a placed signal from a closed vocabulary, shared by
people and models ([pings](play/pings.md)):

```
{"Ping": {"kind": "look" | "go" | "help" | "danger" | "done" | "no",
          "zone_id": u32, "position": {"x": f32, "y": f32} | null}}
```

The zone must exist. A `position`, when given, must lie in that zone (the zone
whose center is nearest) and within the sender's perception range; otherwise
the send is `invalid_target` and charges nothing. A recipient gets the
`position` only if it can see that point when the ping arrives, and the zone
alone otherwise. Two optional `[agents.bandwidth]` fields make pings a scenario
knob: `ping_cost` replaces a ping's base cost, and `channels` lists the payload
kinds scientists may send (for example `["Ping"]`); any other kind is refused
as `channel_closed` and charges nothing. When a config sets either, the episode
info's `bandwidth_budget` carries it (`ping_cost`, `channels`), and the Python
tools offer the ping kind only then.

| kind | base cost |
|---|---|
| `ResourceSighting` | 2 |
| `ThreatAlert` | 2 |
| `PositionReport` | 1 |
| `RoleDeclaration` | 1 |
| `CoordinationRequest` | 3 |
| `CoordinationAck` | 1 |
| `InventoryReport` | 2 |
| `Warning` | 2 |
| `Intent` | 1 |
| `Note` | 1 |
| `FaunaAlert` | 1 |
| `Rally` | 2 |
| `Suspect` | 1 |
| `Ping` | 1 |

Text is charged by length. A message costs its base cost plus one unit per
started 16 bytes of its string fields (UTF-8, summed) beyond the first 16
(`TEXT_FREE_BYTES = 16`): a 40-byte note costs 1 + 2 = 3. A payload whose
strings total more than 120 bytes (`TEXT_MAX_BYTES = 120`) is rejected as
`too_long` and charges nothing; the sim never truncates a message. The budget
gains `refill_per_tick` on ticks divisible by `refill_every_ticks`, up to
`max`.

## Global state and the final score

Every tick the state socket carries a `GlobalState`:

```
{"tick": u64, "sim_time": f64, "base_integrity": f32, "thaw_progress": f32,
 "agent_count": u32, "active_disasters": [string], "fauna_count": u32}
```

When the episode ends the same socket carries the `EpisodeScore` instead, which
has an `outcome` field (`"win"`, `"loss"`, `"partial"` or `"timeout"`) along with
`survival_ticks`, throughput, energy and latency statistics. A consumer tells the
two apart by that field. The sim then exits. Use `final_score` on the control
socket to read the score reliably.

## Spectator stream

With `--zmq-spectate <endpoint>` the sim publishes the full, unfogged world on its
own PUB socket. Each message is a `SpectatorMessage` tagged by `kind`:

- `header`: schema version, `protocol_version`, `config_name`, `seed`,
  `spectate_every`, the `EpisodeInfo`, every resource node (`nodes`), and a
  per-process `run_id`. Sent at startup, every 2 seconds, and after a restore.
  On a config with one, the realized fauna schedule (`fauna_schedule`, with
  optional `species_id` on authored foragers) and corruption schedule
  (`corruption_schedule`, `[{"agent", "tick"}]`, with
  `corruption_dry_run` on a null twin). No observation carries either;
  `thaw-sim --print-corruption-schedule [--seed N]` prints the same list.
- `frame`: every `spectate_every` ticks: `tick`, `sim_time`, `thaw_progress`,
  every agent (position, location, action and progress, last result, inventory,
  energy, corruption phase, last message), every node's quantity, zones, routes,
  base status, fauna, structures and the events since the previous frame. A frame
  whose tick is below the previous one follows a restore.
- `end`: `tick`, `outcome` and the `score`. Once per run, and again if a restore
  rewinds the world and the episode ends again.

A subscriber sees only what is published after it connects. `thaw-bridge`
relays the stream to WebSocket clients, and `tools/viewer/record_spectator.py`
records it to a `.thawrec` file (`[len: u32 LE][msgpack SpectatorMessage]`
records). `thaw-viewer/README.md` covers the viewer side.

## Minimal Python agent

This agent controls every scientist in the config, gathers when it can, and
steps the sim itself. Start the sim with `--json-mode --manual-step` and private
endpoints, for example:

```
target/release/thaw-sim --config episodes/latstress_1x.toml --json-mode --manual-step \
    --zmq-obs tcp://127.0.0.1:47300 --zmq-act tcp://127.0.0.1:47301 \
    --zmq-state tcp://127.0.0.1:47302 --zmq-ctrl tcp://127.0.0.1:47303
```

```python
import json
import struct
import zmq

EP = {k: f"tcp://127.0.0.1:{47300 + i}" for i, k in enumerate(["obs", "act", "state", "ctrl"])}
ctx = zmq.Context()
ctrl = ctx.socket(zmq.REQ)
ctrl.connect(EP["ctrl"])


def request(msg):
    ctrl.send(json.dumps(msg).encode())
    return json.loads(ctrl.recv())


episode = request({"type": "info"})["episode"]
agents = range(episode["agent_count"])
obs = ctx.socket(zmq.SUB)
obs.setsockopt(zmq.RCVTIMEO, 5000)
obs.connect(EP["obs"])
act = ctx.socket(zmq.PUSH)
act.connect(EP["act"])
for a in agents:
    assert request({"type": "register", "agent_id": a})["status"] == "ok"
    obs.setsockopt(zmq.SUBSCRIBE, struct.pack("<I", a))
for a in agents:
    assert request({"type": "ready", "agent_id": a})["status"] == "ok"

for _ in range(200):
    request({"type": "advance_ticks", "count": 1})
    for _ in agents:
        frame = obs.recv()
        agent_id, tick = struct.unpack("<IQ", frame[:12])
        observation = json.loads(frame[12:])
        targets = observation["available_actions"]["can_gather"]
        if targets:
            action = {"Gather": {"resource_node": targets[0]["node_id"]}}
            act.send(struct.pack("<I", agent_id) + json.dumps(action).encode())

print(request({"type": "final_score"}))
```

Dependencies: `pip install pyzmq msgpack` (or the repository's `.venv`). For a
complete controller, read `tools/baselines/heuristic_agent.py`, which plays
whole episodes through the same harness the LLM runner uses.
