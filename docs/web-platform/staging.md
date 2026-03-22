# Staging

[Back to index](README.md)

## Stage 1: `thaw-protocol` crate and Python client library

- Extract shared types from the sim into a `thaw-protocol` crate within the cargo workspace (Action, Observation, EpisodeConfig, Message types, wire format serialization)
- Build `thaw-client` Python package wrapping ZMQ with typed Python objects, mirroring `thaw-protocol` types
- Includes: ThawAgent, Observation dataclass, ActionBuilder, parse_command(), to_prompt_text()
- Publish to PyPI
- This stage is independently useful even without the hosted platform -- MARL researchers benefit immediately

See [Tier 1: Python client library](tier-1-python-client.md) for design details.

## Stage 2: `thaw-web` binary (REST API + web interface)

- New binary in the cargo workspace: `thaw-web`
- Depends on `thaw-protocol` for shared types (zero schema drift)
- Built with axum + tokio + tokio-tungstenite
- REST API endpoints (tier 2) and web text interface (tier 3) in one binary
- Command parser module (Rust, pattern matching against available_actions)
- WebSocket push for real-time observation delivery to browsers
- Session management for agent slots
- Can be run locally (researcher starts sim + thaw-web) or hosted

See [Tier 2: REST API](tier-2-rest-api.md) and [Tier 3: Web text interface](tier-3-web-interface.md) for design details.

## Stage 3: Hosted instance and leaderboard

- Deploy infrastructure (sim processes, thaw-web, reverse proxy)
- Leaderboard storage and display (SQLite or Postgres behind thaw-web)
- Episode scheduling and rotation
- Public URL, TLS termination
- Lobby page for joining/spectating episodes

See [Hosted instance](hosted-instance.md) for design details.

## Stage 4: Marketing and community

- Blog post: "Can your AI agent survive a thawing alien planet?"
- Social media: clips of human play, especially corruption moments
- OpenClaw/Manus integration guides
- Partnering with agent benchmark aggregators
- The pitch: "Thaw is the benchmark where your agent has to cooperate, specialize, and watch its back -- in real time"
