# Thaw ZMQ API Reference

## Socket topology

The sim binds four ZMQ sockets. Agents connect to them.

| Socket   | ZMQ type | IPC endpoint          | TCP endpoint         | Direction        |
|----------|----------|-----------------------|----------------------|------------------|
| obs      | PUB      | ipc:///tmp/thaw-obs   | tcp://0.0.0.0:9100   | sim -> agent     |
| act      | PULL     | ipc:///tmp/thaw-act   | tcp://0.0.0.0:9101   | agent -> sim     |
| state    | PUB      | ipc:///tmp/thaw-state | tcp://0.0.0.0:9102   | sim -> spectator |
| ctrl     | REP      | ipc:///tmp/thaw-ctrl  | tcp://0.0.0.0:9103   | agent <-> sim    |

Default transport is IPC. Pass `--tcp` to the sim to use TCP instead. Pass `--json-mode` for JSON serialization (debugging); default is MessagePack.

## Wire format

### Observation messages (PUB socket)

```
[agent_id:4 bytes LE u32][tick:8 bytes LE u64][payload: msgpack or json]
```

Subscribe to your agent's observations by setting the SUB filter to your agent_id as 4 little-endian bytes.

### Action messages (PUSH socket)

```
[agent_id:4 bytes LE u32][payload: msgpack or json]
```

### Global state messages (PUB socket)

```
[tick:8 bytes LE u64][payload: msgpack or json]
```

Subscribe with empty filter to receive all state updates.

### Control messages (REQ/REP socket)

Request and response are both bare msgpack/json objects (no binary prefix).

## Connection handshake

1. Connect a REQ socket to the ctrl endpoint.
2. Send a `register` request with your agent_id (0 to agent_count-1).
3. Receive a `RegistrationResponse` containing the full episode configuration.
4. Connect SUB socket to obs endpoint, set subscription filter to your agent_id (4 LE bytes).
5. Connect PUSH socket to act endpoint.
6. Send a `ready` request on the ctrl socket.
7. Once all agents are ready, the sim starts ticking and publishing observations.

## Control requests

All requests are JSON/msgpack objects with a `type` field.

### register

```json
{"type": "register", "agent_id": 0}
```

Response on success:

```json
{
  "status": "ok",
  "episode": { ... }
}
```

Response on error:

```json
{"status": "error", "error": "agent_id 5 out of range (max 3)"}
```

### ready

```json
{"type": "ready", "agent_id": 0}
```

Response: `{"status": "ok"}` or error if not registered.

### info

```json
{"type": "info"}
```

Returns the same `RegistrationResponse` as register, without registering. Useful for spectators or late-joining inspectors.

### spectate

```json
{"type": "spectate"}
```

Response:

```json
{"obs_endpoint": "ipc:///tmp/thaw-obs", "state_endpoint": "ipc:///tmp/thaw-state"}
```

### rules

```json
{"type": "rules"}
```

Returns the machine-readable rulebook (contents of `thaw-rules.json`).

## RegistrationResponse schema

```
{
  "status": "ok",
  "episode": {
    "tick_rate": u32,
    "realtime_lock": bool,
    "max_ticks": u64 | null,
    "mode": "endurance" | "extraction" | "scenario",
    "extraction": {                      // present only in extraction mode
      "extraction_tick": u64,
      "required_heat_cells": u32,
      "required_fuel_rods": u32,
      "required_filter_compound": u32
    },
    "scenario_criteria": [...] | null,
    "zones": [
      {
        "zone_id": u32,
        "position": {"x": f32, "y": f32},
        "radius": f32,
        "initial_terrain": "frozen" | "thawing" | "thawed" | "flooded" | "overgrown",
        "initial_thaw_level": f32
      }
    ],
    "routes": [
      {
        "route_id": u32,
        "zone_a": u32,
        "zone_b": u32,
        "initial_traversable": bool,
        "base_traversal_cost": f32
      }
    ],
    "thaw_centers": [
      {"position": {"x": f32, "y": f32}, "intensity": f32}
    ],
    "outpost": {
      "zone_id": u32,
      "position": {"x": f32, "y": f32},
      "initial_integrity": f32,
      "thermal":   {"initial_buffer": f32, "buffer_max": f32, "drain_rate": f32},
      "power":     {"initial_buffer": f32, "buffer_max": f32, "drain_rate": f32},
      "biofilter": {"initial_buffer": f32, "buffer_max": f32, "drain_rate": f32},
      "processing_slots": u32
    },
    "agent_count": u32,
    "spawn_zone": u32,
    "initial_energy": f32,
    "max_energy": f32,
    "energy_regen_rate": f32,
    "perception_range": f32,
    "inventory_slots": u32,
    "bandwidth_budget": {"max": u32, "refill_per_tick": u32},
    "resource_types": ["GeothermalOre", "CryoCrystal", "XenofloraSample"],
    "params": {
      "gather_range": f32,
      "interact_range": f32,
      "build_range": f32,
      "gather_duration": u32,
      "process_duration": u32,
      "build_duration_field_station": u32,
      "build_duration_comm_relay": u32,
      "repair_duration": u32,
      "repel_duration": u32,
      "base_move_cost": f32,
      "base_gather_cost": f32,
      "base_process_cost": f32,
      "base_build_cost": f32,
      "base_repair_cost": f32,
      "base_repel_cost": f32,
      "comm_base_range": f32,
      "movement_speed": f32,
      "exposure_threshold": f32,
      "exposure_decay_rate": f32,
      "repel_threshold": u32,
      "repel_window": u64
    }
  }
}
```

## Observation schema

Published every tick on the obs PUB socket for each registered agent.

```
{
  "tick": u64,
  "sim_time": f64,
  "self_state": {
    "position": {"x": f32, "y": f32},
    "velocity": {"x": f32, "y": f32},
    "energy": f32,
    "max_energy": f32,
    "is_exhausted": bool,
    "current_zone": u32,
    "bandwidth_remaining": u32,
    "biosphere_exposure": f32,
    "corruption_phase": "clean" | "blending" | "assimilated",
    "inventory": [
      {
        "slot_index": u32,
        "item_type": "GeothermalOre" | "CryoCrystal" | ... | null,
        "quantity": u32,
        "quality": f32
      }
    ]
  },
  "last_action_outcome": {
    "action_submitted": {"action_type": string, "target": u64 | null},
    "action_executed": {"action_type": string, "target": u64 | null},
    "result": "success" | "failed_precondition" | "interrupted" | "deflected"
             | "invalid" | "exhausted" | "pending",
    "detail": string | null
  },
  "available_actions": {
    "can_move": bool,
    "can_gather": [
      {
        "node_id": u64,
        "resource_type": string,
        "position": {"x": f32, "y": f32},
        "estimated_quantity": f32,
        "estimated_quality": f32
      }
    ],
    "can_process": [
      {
        "station_id": u64,
        "position": {"x": f32, "y": f32},
        "open_slots": u32,
        "processable_inventory_slots": [u32]
      }
    ],
    "can_deposit": [
      {
        "target_id": u64,
        "target_type": string,
        "position": {"x": f32, "y": f32},
        "accepts": [string],
        "depositable_inventory_slots": [u32]
      }
    ],
    "can_repel": {
      "in_leviathan_zone": bool,
      "leviathan_zone": u32 | null,
      "current_repel_points": u32,
      "repel_threshold": u32,
      "ticks_remaining_in_window": u32 | null
    } | null,
    "can_send_message": {
      "bandwidth_remaining": u32,
      "agents_in_comm_range": [u32]
    } | null,
    "can_build": {
      "has_materials": bool,
      "material_quantity": u32,
      "buildable": [
        {
          "structure_type": "FieldStation" | "CommRelay",
          "material_cost": u32,
          "can_afford": bool
        }
      ]
    } | null,
    "can_repair": [
      {
        "structure_id": u32,
        "structure_type": string,
        "position": {"x": f32, "y": f32},
        "health_fraction": f32
      }
    ]
  },
  "visible_agents": [
    {
      "agent_id": u32,
      "position": {"x": f32, "y": f32},
      "apparent_action": string,
      "is_exhausted": bool
    }
  ],
  "visible_zones": [
    {
      "zone_id": u32,
      "terrain": string,
      "thaw_level": f32,
      "biosphere_activity": f32,
      "has_leviathan": bool,
      "noise_level": f32
    }
  ],
  "visible_resources": [
    {
      "node_id": u64,
      "position": {"x": f32, "y": f32},
      "resource_type": string,
      "estimated_quantity": f32,
      "estimated_quality": f32,
      "accessible": bool,
      "being_gathered_by": u32 | null
    }
  ],
  "visible_fauna": [
    {
      "fauna_id": u32,
      "position": {"x": f32, "y": f32},
      "fauna_type": "Grazer" | "Stalker" | "Leviathan",
      "behavior_state": "Dormant" | "Patrolling" | "Alert" | "Hunting"
                       | "Attacking" | "Retreating" | "Lurking",
      "apparent_target": u32 | null
    }
  ],
  "visible_structures": [
    {
      "structure_id": u32,
      "position": {"x": f32, "y": f32},
      "structure_type": "FieldStation" | "CommRelay",
      "health_fraction": f32,
      "operational": bool
    }
  ],
  "base_status": {
    "integrity": f32,
    "thermal":   {"buffer": f32, "buffer_max": f32, "health": f32, "operational": bool},
    "power":     {"buffer": f32, "buffer_max": f32, "health": f32, "operational": bool},
    "biofilter": {"buffer": f32, "buffer_max": f32, "health": f32, "operational": bool},
    "contamination_level": f32,
    "processing_station": {
      "total_slots": u32,
      "occupied_slots": u32,
      "operational": bool
    },
    "extraction_depot": {
      "heat_cells": {"stored": u32, "required": u32},
      "fuel_rods": {"stored": u32, "required": u32},
      "filter_compound": {"stored": u32, "required": u32},
      "ticks_until_extraction": u64
    } | null
  },
  "messages": [
    {
      "sender": u32,
      "tick": u64,
      "payload": { ... }
    }
  ],
  "events": [...]
}
```

Notes:

- `self_state` is null only before the agent entity is spawned (first tick after ready).
- `last_action_outcome` is null on the first observation.
- `available_actions` tells the agent exactly what it can do right now. Use it.
- `visible_fauna`, `visible_structures` default to empty arrays if absent.
- Stalkers are only visible at 30% of perception range.
- `action_executed` may differ from `action_submitted` if corruption deflected the action.

## Action schema

Send one action per tick on the PUSH socket. If you send nothing, the sim assumes Noop.

All actions are externally tagged JSON/msgpack. Examples:

### Noop

```json
"Noop"
```

### Move

```json
{"Move": {"target": {"x": 100.0, "y": 50.0}}}
```

### Gather

```json
{"Gather": {"resource_node": 42}}
```

`resource_node` is the `node_id` from `available_actions.can_gather`.

### Process

```json
{"Process": {"input_slot": 0, "station": 0}}
```

`station` is the `station_id` from `available_actions.can_process`. Station 0 is the outpost. Stations have a finite number of processing slots: each in-flight Process occupies one slot for its full duration (`base_status.processing_station.occupied_slots` counts them), and dispatching Process at a station with no open slot fails with `failed_precondition` ("all processing slots occupied"). Slots free when the process completes or is interrupted. Set `building_material: true` to produce BuildingMaterial instead of the normal processed good:

```json
{"Process": {"input_slot": 0, "station": 0, "building_material": true}}
```

### Deposit

```json
{"Deposit": {"target": 0, "slot": 1}}
```

`target` 0 = outpost, 1 = extraction depot. `slot` is the inventory slot index to deposit from.

### Build

```json
{"Build": {"structure_type": "FieldStation", "position": {"x": 50.0, "y": 30.0}}}
```

Valid structure types: `FieldStation`, `CommRelay`.

### Repair

```json
{"Repair": {"target": 5}}
```

`target` is the `structure_id` from `available_actions.can_repair`.

### Repel

```json
{"Repel": {"zone": 2}}
```

`zone` is the zone_id containing the leviathan.

### SendMessage

```json
{
  "SendMessage": {
    "message": {
      "sender": 0,
      "tick": 100,
      "payload": {
        "ResourceSighting": {
          "position": {"x": 200.0, "y": 50.0},
          "resource_type": "GeothermalOre",
          "quantity": 30.0
        }
      }
    },
    "target": {"Agent": 1}
  }
}
```

Target variants: `{"Agent": u32}` or `"Broadcast"`.

Message payload variants (see rulebook for bandwidth costs):

```
{"ResourceSighting": {"position": {x, y}, "resource_type": string, "quantity": f32}}
{"ThreatAlert": {"position": {x, y}, "fauna_count": u32}}
{"PositionReport": {"position": {x, y}, "current_action": string}}
{"RoleDeclaration": {"role": string}}
{"CoordinationRequest": {"task": string, "position": {x, y}, "needed_agents": u32}}
{"CoordinationAck": {"request_id": u32, "eta_ticks": u32}}
{"InventoryReport": {"contents": [["HeatCell", 3], ["FuelRod", 1]]}}
{"Warning": {"target_agent": u32, "reason": string}}
```

## Global state (spectator)

Published every tick on the state PUB socket.

```
{
  "tick": u64,
  "sim_time": f64,
  "base_integrity": f32,
  "thaw_progress": f32,
  "agent_count": u32,
  "active_disasters": [string],
  "fauna_count": u32
}
```

## Minimal Python agent

```python
import json
import struct
import zmq

AGENT_ID = 0

ctx = zmq.Context()

# 1. Register
ctrl = ctx.socket(zmq.REQ)
ctrl.connect("ipc:///tmp/thaw-ctrl")
ctrl.send(json.dumps({"type": "register", "agent_id": AGENT_ID}).encode())
resp = json.loads(ctrl.recv())
assert resp["status"] == "ok"
episode = resp["episode"]

# 2. Subscribe to observations
obs = ctx.socket(zmq.SUB)
obs.connect("ipc:///tmp/thaw-obs")
obs.setsockopt(zmq.SUBSCRIBE, struct.pack("<I", AGENT_ID))
obs.setsockopt(zmq.RCVTIMEO, 5000)

# 3. Connect action socket
act = ctx.socket(zmq.PUSH)
act.connect("ipc:///tmp/thaw-act")

# 4. Signal ready
ctrl.send(json.dumps({"type": "ready", "agent_id": AGENT_ID}).encode())
assert json.loads(ctrl.recv())["status"] == "ok"

# 5. Main loop
while True:
    msg = obs.recv()
    agent_id = struct.unpack("<I", msg[0:4])[0]
    tick = struct.unpack("<Q", msg[4:12])[0]
    observation = json.loads(msg[12:])

    # Decide action based on observation
    action = "Noop"

    # Example: gather if possible
    if observation["available_actions"]["can_gather"]:
        node = observation["available_actions"]["can_gather"][0]
        action = {"Gather": {"resource_node": node["node_id"]}}

    # Send action
    payload = json.dumps(action).encode()
    act.send(struct.pack("<I", AGENT_ID) + payload)
```

Run the sim with `--json-mode` for this example. For production agents, use msgpack for lower overhead:

```python
import msgpack

# Serialize action
payload = msgpack.packb(action)

# Deserialize observation
observation = msgpack.unpackb(msg[12:], raw=False)
```

Dependencies: `pip install pyzmq msgpack`
