# Tier 2: REST API

[Back to index](README.md) | [Architecture overview](architecture.md)

## Purpose

Provide structured programmatic access without requiring ZMQ. For agent builders who want JSON over HTTP -- the lingua franca of web APIs. Slightly higher latency than ZMQ but zero dependency beyond `requests` or `fetch`.

## Design

The REST API is served by `thaw-web`, the Rust web server binary built with axum. It connects to the Thaw sim's ZMQ sockets as a client, then exposes REST endpoints. Because `thaw-web` shares type definitions with the sim via the `thaw-protocol` crate, the JSON schemas are generated directly from the same Rust types that define the wire format -- no hand-maintained API spec that can drift.

## Endpoints

```
POST /register              -- register an agent (agent_id in request body), returns episode config
POST /ready                 -- signal ready to start (agent_id in request body)
GET  /agent/{id}/observe    -- returns current observation as JSON
POST /agent/{id}/action     -- submits action JSON, returns immediately
GET  /state                 -- returns global state (base health, thaw, tick)
GET  /rules                 -- returns machine-readable rulebook
```

The `/agent/{id}/observe` endpoint returns the observation for the most recent tick. If called multiple times between ticks, it returns the same observation. If the agent is slow and misses ticks, it always gets the latest. There is no queuing -- this is a snapshot, not a stream.

The `/agent/{id}/action` endpoint accepts action JSON matching the spec's Action schema. Validation happens in the sim; the REST server just forwards the action. The response is immediate (HTTP 200 with an ack). The action outcome appears in the next observation's `last_action_outcome`.

## Action JSON examples

```json
{ "action": "Gather", "resource_node": 47 }
{ "action": "Move", "target": [34.2, 12.7] }
{ "action": "Process", "input_slot": 0, "station": 12 }
{ "action": "Deposit", "target": 1, "slot": 0 }
{ "action": "SendMessage", "target": 2, "payload": {
    "type": "ResourceSighting",
    "position": [50.0, 22.3],
    "resource_type": "CryoCrystal",
    "quantity": 10.0
  }
}
{ "action": "Noop" }
```

## Architecture note

The `thaw-web` server is a separate process from the sim. It connects to the sim's ZMQ sockets just like any other agent. From the sim's perspective, `thaw-web` IS the agent -- it subscribes to observations and pushes actions. The web server manages the mapping between HTTP clients and ZMQ agent IDs.

For the [hosted version](hosted-instance.md), a single `thaw-web` process serves all active episodes, routing requests to the correct sim process by episode ID via ZMQ endpoint mapping. Within each episode, `thaw-web` manages all agent slots. An HTTP client claims a slot via `/register`, then polls `/agent/{id}/observe` and posts to `/agent/{id}/action` for their slot. Multiple HTTP clients can connect for different agent slots simultaneously. axum's async runtime (tokio) handles concurrent HTTP connections efficiently -- hundreds of polling clients are trivial.

## Latency

HTTP request-response over localhost adds 2-10ms per round trip. At the hosted version's 1-2Hz tick rate (500-1000ms per tick), this is negligible. At the NeurIPS 60Hz rate, it would be significant -- which is why tier 1 (ZMQ) remains the recommended path for competitive use.
