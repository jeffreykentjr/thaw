# Tier 1: Python Client Library (`thaw-client`)

[Back to index](README.md) | [Architecture overview](architecture.md)

## Purpose

Reduce the integration effort for Python-based agents from "understand ZMQ, MessagePack, and our full wire protocol" to "pip install and write your decision function." This is the recommended path for anyone building a serious agent in Python. The client library wraps the same ZMQ protocol and MessagePack wire format defined by the `thaw-protocol` Rust crate, but exposes it as idiomatic Python.

## Design

A Python package that wraps the ZMQ interface with typed Python objects and convenience methods.

```python
from thaw_client import ThawAgent, ActionBuilder

agent = ThawAgent(agent_id=0, endpoint="ipc:///tmp/thaw")
# derives socket paths by convention: thaw-obs (SUB), thaw-act (PUSH), thaw-ctrl (REQ)
config = agent.register()  # returns parsed EpisodeConfig

for obs in agent.observations():
    # obs is a typed Python dataclass with attribute access
    # obs.self_state.energy, obs.available_actions.can_gather, etc.

    if obs.available_actions.can_gather:
        nearest = min(obs.available_actions.can_gather,
                      key=lambda n: dist(obs.self_state.position, n.position))
        agent.submit(ActionBuilder.gather(nearest.node_id))
    else:
        agent.submit(ActionBuilder.move_toward(some_position))
```

## Key components

**`ThawAgent`** -- manages ZMQ connections (SUB for observations, PUSH for actions, REQ for control). Handles registration handshake. Provides an iterator over observations that blocks until the next tick's observation arrives.

**`Observation`** -- a parsed Python dataclass mirroring the spec's Observation struct. All fields accessible as typed attributes. `obs.self_state.energy` returns a float, `obs.available_actions.can_gather` returns a list of `GatherableNode` objects, etc.

**`ActionBuilder`** -- constructs valid action MessagePack payloads. `ActionBuilder.gather(node_id)`, `ActionBuilder.move_toward(position)`, `ActionBuilder.process(slot, station_id)`, `ActionBuilder.send_message(target, payload)`, etc. Prevents malformed actions by construction.

**`obs.to_prompt_text()`** -- formats the observation as a human/LLM-readable string. Includes the available actions menu with IDs. This is the bridge for LLM agent authors: read the prompt text, feed it to your LLM, parse the LLM's response to select from available actions.

```python
prompt = obs.to_prompt_text()
# "You are at (34.2, 12.7) in zone 5 (thawing, 0.41).
#  Energy: 73/100. Inventory: [GeothermalOre x8, empty, empty, empty].
#
#  AVAILABLE ACTIONS:
#    GATHER 47 -- GeothermalOre, ~15 qty, 12m north
#    GATHER 52 -- GeothermalOre, ~8 qty, 20m northeast
#    DEPOSIT THERMAL -- deposit HeatCells at thermal buffer
#    MOVE [x y] -- move to coordinates
#    SEND [agent_id] [message] -- send typed message
#    NOOP -- do nothing
#
#  VISIBLE CREW: Agent 2 gathering at node 47. Agent 3 moving south.
#  VISIBLE THREATS: 2 grazers patrolling zone 5, not agitated.
#  BASE: Thermal 34% | Power 67% | Biofilter 89% | Integrity 91%
#  LAST ACTION: GATHER 47 -- success (8 ore collected)"
```

**`parse_command(text, available_actions)`** -- a utility function that parses natural language or semi-structured text into an Action, given the available actions context. This is a Python reimplementation of the same parsing logic used by the [web interface](tier-3-web-interface.md) (tier 3), where the canonical implementation is a Rust module in `thaw-web`. It lives in the client library so LLM agent authors can use it directly without running the web server.

```python
response = llm.generate(prompt)  # "gather the closer ore"
action = parse_command(response, obs.available_actions)
# resolves "closer ore" to node 47 (nearer), returns ActionBuilder.gather(47)
agent.submit(action)
```

## Package structure

```
thaw-client/
  pyproject.toml
  src/thaw_client/
    __init__.py
    agent.py          -- ThawAgent (ZMQ connection, registration, observation iterator)
    observation.py    -- Observation dataclass, to_prompt_text()
    action.py         -- ActionBuilder, Action types
    config.py         -- EpisodeConfig, RegistrationResponse parsing
    parser.py         -- parse_command() natural language -> Action
    protocol.py       -- wire format (msgpack serialization/deserialization)
```

## Dependencies

`pyzmq`, `msgpack`, `dataclasses` (stdlib). No ML dependencies. No LLM. The parser in `parser.py` is a Python reimplementation of the same pattern matching logic used in `thaw-web`'s Rust parser -- regex and fuzzy string matching against the available actions list.

## Testing

The client library's test suite connects to a running Thaw sim and runs a complete episode with a scripted agent (gather -> process -> deposit loop). This doubles as an integration test for the sim's wire protocol.
