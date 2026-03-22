# Thaw

*Spring is coming.*

Thaw is a continuous-time cooperative multi-agent benchmark. A Bevy ECS simulation runs the world; agents connect over ZMQ sockets and exchange MessagePack (or JSON) messages. The setting: a research outpost on a thawing planet, where a team of agents must gather resources, maintain failing subsystems, and deal with an awakening biosphere that includes hostile fauna, environmental disasters, and a corruption mechanic that can turn agents against their team. The benchmark tests coordination, resource logistics, communication under uncertainty, and social deduction.

## Quick start

Install dependencies:

```
pip install pyzmq msgpack
```

Build and start the sim (requires Rust 1.94+ and cmake):

```
cargo build --release
cargo run -- --json-mode
```

In another terminal, run this Python agent. It connects, registers, receives observations, and gathers the first available resource each tick.

```python
import json
import struct
import zmq

AGENT_ID = 0

ctx = zmq.Context()

# Register with the sim
ctrl = ctx.socket(zmq.REQ)
ctrl.connect("ipc:///tmp/thaw-ctrl")
ctrl.send(json.dumps({"type": "register", "agent_id": AGENT_ID}).encode())
resp = json.loads(ctrl.recv())
assert resp["status"] == "ok"
episode = resp["episode"]

# Subscribe to observations
obs = ctx.socket(zmq.SUB)
obs.connect("ipc:///tmp/thaw-obs")
obs.setsockopt(zmq.SUBSCRIBE, struct.pack("<I", AGENT_ID))
obs.setsockopt(zmq.RCVTIMEO, 5000)

# Connect action socket
act = ctx.socket(zmq.PUSH)
act.connect("ipc:///tmp/thaw-act")

# Signal ready
ctrl.send(json.dumps({"type": "ready", "agent_id": AGENT_ID}).encode())
assert json.loads(ctrl.recv())["status"] == "ok"

# Main loop
while True:
    msg = obs.recv()
    tick = struct.unpack("<Q", msg[4:12])[0]
    observation = json.loads(msg[12:])

    action = "Noop"
    if observation["available_actions"]["can_gather"]:
        node = observation["available_actions"]["can_gather"][0]
        action = {"Gather": {"resource_node": node["node_id"]}}

    act.send(struct.pack("<I", AGENT_ID) + json.dumps(action).encode())
```

This uses `--json-mode` for readability. For production agents, use MessagePack instead:

```python
import msgpack

# Serialize action
payload = msgpack.packb(action)

# Deserialize observation
observation = msgpack.unpackb(msg[12:], raw=False)
```

The default config expects 4 agents. The sim starts ticking once all registered agents send `ready`. To test with a single agent, create a config with `agent_count = 1` or register all four agent IDs from one process.

## Building and running

```
cargo build --release
cargo run -- --config episodes/standard.toml
```

CLI flags:

| Flag | Effect |
|------|--------|
| `--config <path>` | Episode config file (default: `episodes/standard.toml`) |
| `--tcp` | Use TCP transport instead of IPC |
| `--json-mode` | JSON serialization instead of MessagePack |
| `--realtime` | Lock sim to real-time tick rate |
| `--metrics-path <path>` | Binary metrics log file (default: `thaw-metrics.bin`) |

Requirements: Rust stable (1.94+) and cmake. The ZMQ dependency vendors libzmq from source, so no system libzmq package is needed.

## Episode configs

The `episodes/` directory has several configs for different testing scenarios:

| Config | Mode | Focus |
|--------|------|-------|
| `standard.toml` | Endurance | Balanced defaults, 4 agents, 5 zones |
| `baseline.toml` | Endurance | No disasters, no corruption (baseline testing) |
| `corruption_onset.toml` | Scenario | High biosphere, tests corruption detection |
| `trust_inference.toml` | Scenario | Fast corruption, tests team trust inference |
| `flood_cascade.toml` | Endurance | Progressive route severance |
| `single_plague.toml` | Endurance | Resource plague at tick 500 |
| `full_gauntlet.toml` | Endurance | Stress test with many disaster types |
| `late_game_crisis.toml` | Endurance | High initial thaw, immediate crisis |

## Documentation

[docs/rulebook.md](docs/rulebook.md) covers all game mechanics: actions, energy, inventory, fauna, corruption, communication, outpost subsystems, scoring, and disasters. Read this to understand how the world works.

[docs/api.md](docs/api.md) covers the ZMQ protocol: socket topology, wire format, handshake sequence, and the full schemas for observations, actions, and global state. Read this to build an agent.

The sim also serves a machine-readable rulebook over the control socket. Send `{"type": "rules"}` to get the contents of [thaw-rules.json](thaw-rules.json), which agents can parse at startup to reason about game mechanics programmatically.

## Design

The technical specification describes the design rationale, benchmark goals, and the full world model. It is a design document, not user-facing documentation. The docs above describe the software as built.

## License

See LICENSE.
