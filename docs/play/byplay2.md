# Byplay 2.0 game server

Byplay 2.0 hosts Thaw games for humans and bots. It owns the website and service
lifecycle; [Thaw](thaw.md) owns the simulation, realtime session, commander
knowledge, and order engine. This is proposed work, not an existing service.

## Recommended architecture

Use Rust with Axum/Tokio for HTTP, WebSockets, and worker supervision, Postgres
for durable service data, and a small TypeScript web shell for account and room
screens. Embed the existing Bevy browser viewer for the game. Keep HTTP and
game worker processes separate so a busy simulation cannot starve health
checks or lobby requests.

Initially, one worker runs the shared Thaw Python session runtime and Rust sim
for one game. The server uses a private worker interface to install controller
grants and relay player commands and filtered events. The worker process
boundary keeps Python reuse possible without placing gameplay in the Rust web
server. Publish compatible worker and viewer artifacts together. Private ZMQ
endpoints and spectator truth are never public origins.

```mermaid
flowchart LR
    Browser[Browser shell and Bevy viewer] --> API[Byplay HTTP and WebSocket API]
    Agent[External player or OpenClaw] --> API
    API --> DB[(Postgres: identities, rooms, results)]
    API --> Worker[Thaw session worker]
    Worker --> Sim[Rust Bevy simulation]
    Policy[Built-in scripted or LLM player] --> Worker
```

Byplay admission decides whether to start another worker. Thaw advances the
game clock. Built-in policies use filtered player observations and legal
commands even when they live beside the worker. The server supplies LLM
credentials and budget policy, not privileged game knowledge.

## Rust versus Phoenix

| Choice | Advantages here | Costs here |
| --- | --- | --- |
| Rust/Axum | Existing Rust protocol, one server toolchain beside the sim, familiar C-note patterns, direct subprocess and resource control | Explicit lifecycle, backpressure, and reconnect engineering; less built-in lobby UI than LiveView |
| Elixir/Phoenix | Strong process supervision, channels, presence, and productive lobby UI; original Byplay offers concrete examples | Another service language, process/protocol integration to maintain, and much old client/auth behavior still needs rebuilding |

Rust is the baseline recommendation, not a claim that Bevy requires a Rust
server. Phoenix remains viable if its development speed outweighs the extra
integration surface. Avoid an in-process sim NIF in either design: external
game workers give clearer isolation, shutdown, memory accounting, and failure
handling. The old Fly deployment and distributed Erlang layout are not required.

## Human and agent feature set

| Capability | Guest demo | Public release |
| --- | --- | --- |
| Entry | Display name, guest session, tutorial, quickplay | Optional persistent account and recoverable identity |
| Rooms | Create a private room, invite, join, choose preset and role | Public discovery, filters, readiness, owner controls, capacity queue |
| Player mix | Human commander, single-scientist players, scripted backfill, external bots | Bot-only rooms and clearly labeled optional LLM teammates |
| Connection | Reconnect, tab takeover, connection status | Durable account association and tested replacement rules |
| Results | Outcome and contributions; play again or leave | Account history and tutorial progress |
| Conduct | Room leave/kick and bounded text | Report, block, room-owner moderation, operator removal, and abuse limits |
| Documentation | Quick-start and complete guest/player API guide | Account/token guide, room rules, privacy and retention notice, service help |

Accounts are optional for play. Begin persistent accounts with a replaceable
OIDC provider integration rather than building password recovery and credential
storage into the game. Support guest-to-account association, logout, account
deletion, and scoped revocable player tokens. A guest bootstrap is automatable;
an API player does not need a paid provider credential to join a scripted room.
Browser sessions use secure cookies; automated clients receive scoped bearer
credentials. Both resolve to the same authorization checks.

## Room and controller lifecycle

Model rooms as waiting, starting, running, and ended, with service failures
visible in the final state. The owner chooses curated presets and control
roles while waiting. Freeze configuration at launch. Do not expose arbitrary
episode files, Lua uploads, research settings, or provider model IDs from an
unrestricted client field.

A commander can own several scientists; other room members can claim available
single-scientist roles. Unclaimed scientists receive filtered scripted players
when the game starts. Show those assignments before readiness. Joining a
running game may take over a scripted role through an explicit handoff; it
never displaces another active player silently. Human, scripted, external-bot,
and LLM controllers share one assignment model.

Assignment labels follow Thaw's disclosure rules and cannot encode a hidden
victim or secret role. Public presets need a safe mix of controller kinds;
research policy names are not lobby labels.

Use a 60-second reconnect grace period as the initial service default. During
that interval, Thaw keeps advancing and accepted orders continue. A returning
client receives fresh state without replaying commands twice. After grace,
replace the disconnected controller with scripted players through Thaw's
handoff interface. A room with no connected external players may finish under
bots, bounded by its lifetime and capacity policy. Bot-only rooms remain valid
but need quotas so they cannot occupy every demo worker.

Persist room metadata and terminal results. A worker crash ends the current
game with a service-error result; the first release does not promise live-game
recovery from a database. Reconnect to a running worker is different from
recovering a crashed simulation. On deployment, stop new admission and drain
active games before terminating the old worker version.

## Player API and OpenClaw

Version the HTTP player API. It covers guest identity, account token handling,
preset and help discovery, room creation/listing/detail, invitations, joining,
role selection, readiness, launch, leaving, filtered observation, commands and
orders, messages, reconnect, and results. Document room-owner permissions.
Provide a WebSocket event stream for room and gameplay updates; simple clients
can use HTTP observations and commands. A player cannot call reset, snapshot,
restore, tick advancement, hidden configuration, or research-trace exports.

Give human and bot requests the same authorization and game semantics.
Document retryable errors and idempotency for commands and room mutations.
Lobby messages are separate from in-game communication: the lobby channel
cannot become an unrestricted team radio while a game is running. Live
spectators use an allowed team projection; unrestricted truth is available
only when the game ends.

Build the OpenClaw integration as a small player client or skill over these
documented APIs. Include an example that discovers a room, joins, readies,
plays offered actions, reconnects, and reads the outcome. A browser agent also
needs accessible names and stable semantic controls in the lobby. Test both
paths; the old Byplay integration guide alone was not a working integration.
The existing local research MCP server is not the public-site player API.

## Reuse from Byplay and C-note

The focused source review used the private
[original Byplay repository](https://github.com/jeffreykentjr/byplay) and the
[C-note repository](https://github.com/Chelis-Lang/c-note). It inspected current
implementation, not the projects' full histories.

| Source | Reuse or adapt | Build again or omit |
| --- | --- | --- |
| Byplay episode supervision and lobby | Room lifecycle, bot backfill, process isolation, and launch lessons | Volatile authority, incomplete disconnect cleanup, and restart assumptions |
| Byplay commander observation transforms | Team-observation union rules and useful test cases | Implement the capability in Thaw, not Phoenix or the site |
| Byplay REST auth and feature-test clients | Episode-token binding, browser plus API mixed-game scenarios | Add account identity, room creation/configuration parity, and fresh API examples |
| Byplay client and deployment | Player-flow lessons | Pixi renderer, Rustler codec with vendored protocol, Fly configuration, and distributed Erlang topology |
| C-note Rust service | Axum/Tokio/Postgres layout, auth-provider seam, quota patterns, health checks, and subprocess isolation | Adapt cookie auth for player bearer tokens and isolate game CPU from web serving |
| C-note infrastructure | Container, deployment, secrets, and backup patterns | Do not copy the full always-on Fargate, NAT, endpoint, and database footprint for a small demo |

Original Byplay had episode credentials but no persistent user account flow.
Its REST API supported discovery, registration, observations, actions, and
results, but lacked complete create/configure parity. OpenClaw support was a
proposal with stale examples. Treat the old code as concrete design and test
references; do not assume a documentation claim means a finished feature.

## Operations and release checks

Enforce concurrent-room, guest, account, bot-only, and command-rate limits.
Track admission failures, worker CPU/RSS, scheduler lag, command-result latency,
disconnects, protocol errors, and terminal reasons. Reserve web-serving capacity
instead of giving every core to simulations. Keep logs bounded and avoid
storing credentials or private messages in routine request logs.

Store only the service data required for accounts, progress, results, and
support, with an explicit retention notice. Any human research collection is
a separately consented workflow. Keep AWS-specific storage, email, and identity
configuration behind deployment/provider seams; local development uses the
same service containers and Postgres.

Release checks include a browser human plus an API bot completing a game, two
human clients, commander and single-scientist roles, public/private discovery,
wrong-room credentials, unauthorized scientist commands, duplicate submits,
disconnect and takeover, graceful drain, worker crash, capacity rejection, and
backup restore. Free scripted clients should cover these before any paid calls.
