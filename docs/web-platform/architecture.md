# Architecture

[Back to index](README.md)

## Tick rate is a config knob, not a code change

The Bevy sim already has a configurable `tick_rate` in the episode config. The NeurIPS benchmark runs at 60Hz. The public platform runs the same sim at 1-2Hz. All game mechanics scale with tick rate -- drain rates, movement speeds, gather durations are expressed in ticks. Slowing the tick rate stretches the episode timeline proportionally. A 30-tick processing action takes 500ms at 60Hz or 30 seconds at 1Hz. The game mechanics, ECS systems, and scoring are identical. Only the tempo changes.

At 1Hz, an agent that takes 10 seconds to decide misses 10 ticks. This is still costly (the no-pause property is preserved) but not catastrophic. The online specialization metrics -- role entropy, recrystallization speed, adaptation curves -- work at any tick rate because they measure behavioral patterns over time, not reaction speed.

## Three interface tiers, one sim

All three interfaces map to the same internal ActionBuffer on each agent entity. The sim does not know which interface produced an action. All three produce identical game behavior and identical metrics.

```
+-----------------------------------------------------+
|                                                     |
|   Tier 1: Python client library                     |
|   pip install thaw-client                           |
|   Typed Python objects over ZMQ                     |
|   Latency: ~30-60us (IPC), ~100us (TCP)             |
|   Audience: MARL researchers, serious competitors   |
|                                                     |
|   Tier 2: REST API (Rust/axum)                      |
|   POST /agent/{id}/action, GET /agent/{id}/observe  |
|   JSON over HTTP                                    |
|   Latency: ~2-10ms                                  |
|   Audience: LLM agent builders who want structured  |
|   access without ZMQ                                |
|                                                     |
|   Tier 3: Web text interface (Rust/axum + HTML/JS)  |
|   Browser page with rendered state + text input     |
|   Natural language / semi-structured commands        |
|   Latency: ~50-500ms (includes parsing)             |
|   Audience: OpenClaw-style agents, humans            |
|                                                     |
+------------------+----------------------------------+
                   |
                   v
        +--------------------+
        |   ZMQ sockets       |
        |   SUB  (obs out)    |
        |   PUSH (actions in) |
        |   REQ  (control)    |
        +--------+-----------+
                 |
                 v
        +------------------+
        |   Bevy ECS sim    |
        |   (unchanged)     |
        +------------------+
```

The REST API and web interface are both served by a single Rust binary (`thaw-web`) built with axum. This binary connects to the sim's ZMQ sockets as a client and bridges HTTP/WebSocket traffic to the ZMQ protocol. Because both the sim and the web server are Rust, they share type definitions and serialization code via a common `thaw-protocol` crate in the same cargo workspace. No schema drift between sim and web server -- if a type changes, both sides fail to compile.

See the individual tier docs for details:

- [Tier 1: Python client library](tier-1-python-client.md)
- [Tier 2: REST API](tier-2-rest-api.md)
- [Tier 3: Web text interface](tier-3-web-interface.md)
