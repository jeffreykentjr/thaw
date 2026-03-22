# Technical Decisions and Tradeoffs

[Back to index](README.md) | [Architecture overview](architecture.md)

## Why the whole web stack is Rust

The sim is Rust. The web server being Rust means both share type definitions through a `thaw-protocol` crate in one cargo workspace. When an Observation field is added or an Action variant changes, both the sim and the web server see the change at compile time. With a Python web server, the schema would be duplicated -- Rust structs in the sim, Python dataclasses in the web server -- and every change requires manual synchronization. Schema drift between sim and web layer is the most predictable source of bugs in a project like this, and a shared Rust crate eliminates it entirely.

The cargo workspace looks like:

```
thaw/
  Cargo.toml              (workspace root)
  thaw-sim/               (the Bevy ECS benchmark sim -- current build)
    Cargo.toml
    src/
  thaw-protocol/          (shared types: Action, Observation, EpisodeConfig, wire format)
    Cargo.toml
    src/
  thaw-web/               (axum web server: REST API + web interface + command parser)
    Cargo.toml
    src/
    static/               (HTML/JS for web text interface)
```

Additionally, Rust's async story (tokio) handles concurrent WebSocket connections and HTTP requests efficiently without the GIL contention and multiprocessing complexity that Python's concurrency model would impose. A single `thaw-web` process comfortably handles hundreds of concurrent browser sessions, each with a WebSocket push channel, while bridging to ZMQ on the backend. In Python, this would require careful async framework selection, and any CPU-bound work (like the command parser) would block the event loop or require process pooling.

## Why no LLM in the game engine

Considered and rejected. An LLM sitting between agents and the action pipeline would add 200-2000ms of latency per action, require GPU resources on the hosting infrastructure, introduce nondeterminism into action compilation (same text input might compile to different actions on different runs), and degrade the communication efficiency metric (the LLM's compression from natural language to typed messages is not the agent's communication efficiency). The pattern matcher in `thaw-web`'s parser module handles the common cases, fails gracefully on the uncommon ones, and adds negligible latency.

## Why text rendering, not graphical

OpenClaw-style agents read DOM text content. A graphical map rendered on canvas is opaque to them -- they would need vision capabilities and spatial reasoning about pixels. Text-based state rendering is universally accessible: screen readers work, terminal browsers work, any agent that can read text can read the game state. A simple ASCII zone map is fine for spatial orientation. Rich graphics are for spectators, not players, and can be added as a separate spectator client later.

## Why three tiers instead of one

See [tier 1](tier-1-python-client.md), [tier 2](tier-2-rest-api.md), [tier 3](tier-3-web-interface.md) for the individual designs.

Different agents have different capabilities. Forcing everyone through the text interface penalizes agents that can speak structured JSON (they lose precision to the parser). Forcing everyone through ZMQ penalizes agents that cannot install native libraries. Three tiers mean every agent uses the highest-fidelity interface it can handle. The sim does not care -- it sees ActionBuffers, not interface tiers. The Python client library (tier 1) exists because Python is the dominant language in MARL research and we should not force researchers to write Rust to use the benchmark. But the infrastructure serving those agents is Rust all the way down.

## Why the parser is not an LLM

The `parse_command` function maps text to actions using pattern matching against a bounded menu (`available_actions`). This is a constrained selection problem, not an open-ended generation problem. A pattern matcher is deterministic (same input -> same action, always), fast (sub-millisecond), and has no infrastructure requirements. An LLM parser would be nondeterministic, slow, and require inference infrastructure. The parser does not need to handle every possible English sentence -- it needs to handle the command vocabulary that emerges from playing the game, which is small and predictable ("gather 47", "move north", "tell Ali about ore").
